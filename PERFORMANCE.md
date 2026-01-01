# Performance Optimization Guide

This document describes performance optimizations implemented for handling 100+ concurrent users.

## Optimizations Implemented

### 1. Module-Level Generator Map
**Location**: `app/data_generator/__init__.py`

**Before**: `_GENERATOR_MAP` dictionary was created on every function call
**After**: Moved to module-level, created once at import time

**Impact**: Eliminates ~80 dictionary creations per second at 100 req/s

### 2. Caching for Mimesis/Faker Instances
**Location**: `app/data_generator/base.py`

**Before**: `Person()` and `Faker()` instances created on every name generation
**After**: Cached instances per locale in `_person_cache` and `_faker_cache`

**Impact**: 
- Reduces object creation overhead
- Faster name generation (no repeated initialization)
- Cached per locale to reduce initialization cost

**Note**: Cached Faker/Mimesis instances may carry mutable state. If thread-safety issues arise, switch to per-thread caches or per-request instances.

**Cache Functions**:
- `_get_cached_person(locale)` - Returns cached Person instance
- `_get_cached_faker(locale)` - Returns cached Faker instance
- `_get_cached_address(locale)` - Returns cached Address instance

### 3. BIN Information Caching
**Location**: `app/api.py`, `app/bot.py`

**Before**: BIN lookup executed on every request
**After**: Results cached in `_bin_info_cache` dictionary

**Impact**: 
- Instant lookup for repeated BIN queries
- Reduces computation for common BINs
- Shared cache across all requests in the same process

**Note**: 
- BIN cache keys are normalized to 6-digit prefixes to prevent cache fragmentation
- Inputs with <6 digits are not cached (returns lookup result directly, supports partial matching)
- Zero-padding is avoided to prevent accidental wrong lookups
- Always returns copies to prevent caller mutation of cached data
- If 8-digit BIN support is added, normalization should be extended accordingly

### 4. pgeocode Instance Caching
**Location**: `app/data_generator/base.py`

**Already Implemented**: `_pgeocode_cache` caches pgeocode.Nominatim instances
**Status**: Working as expected

### 5. Identity Tracker Optimization
**Location**: `app/identity_tracker.py`

**Enhancement**: Added contextvars support for per-request isolation
**Status**: Thread-safe with threading.Lock, supports async contexts

**Functions**:
- `get_tracker()` - Get context-specific or global tracker
- `set_tracker()` - Set tracker for current context

### 6. Country Lookup Optimization
**Location**: `app/data_generator/base.py`

**Already Optimized**: `COUNTRY_LOOKUP` is a module-level dictionary
**Status**: O(1) lookup, no further optimization needed

## Performance Characteristics

### Expected Performance (100 concurrent users)

#### Profile Generation
- **Without cache**: ~50-100ms per request
- **With cache**: ~20-50ms per request
- **Improvement**: 2-3x faster

#### BIN Lookup
- **Without cache**: ~1-5ms per request
- **With cache**: ~0.1-0.5ms per request (cache hit)
- **Improvement**: 10-50x faster for repeated queries

#### Name Generation
- **Without cache**: ~10-30ms per request
- **With cache**: ~2-5ms per request
- **Improvement**: 5-6x faster

### Memory Usage

- **Person cache**: ~1-2MB (depends on locales used)
- **Faker cache**: ~1-2MB (depends on locales used)
- **BIN cache**: ~100KB (typical usage)
- **Total overhead**: ~2-4MB per process for significant performance gains

**Multi-Worker Note**: If running multiple worker processes (e.g., `uvicorn --workers N` or gunicorn), each worker maintains its own caches. Total memory overhead scales with worker count (e.g., 4 workers = ~8-16MB total cache memory).

## Concurrency Considerations

### Thread Safety

**Dictionary Cache Reads**: 
- Dict reads are safe under CPython's GIL for concurrent reads
- Cache population may race (duplicate initialization possible) but does not affect correctness
- If duplicate initialization is undesirable, guard creation with a lock or use `dict.setdefault()`

**Faker/Mimesis Instances**:
- Cached per locale to reduce initialization cost
- Some providers may carry mutable state (randomness, internal caches)
- **If thread-safety issues arise**:
  - **Option 1**: Cache per-thread (cheap, robust) using `threading.local()`
  - **Option 2**: Keep cached instances but avoid shared mutable state (don't let them share RNG state across requests)
  - **Option 3**: Per-request instances (eliminates caching benefits but guarantees isolation)

**Identity Tracker**:
- Uses `threading.Lock()` for thread-safe operations
- Supports async contexts via contextvars

**FastAPI**:
- Handles async/await properly
- Each request runs in its own context

### Cache Invalidation
- **Person/Faker caches**: Never invalidated (instances are reused)
- **BIN cache**: Never invalidated (static data)
- **Identity tracker**: Reset per request (via `tracker.reset()`)

### Multi-Worker Deployments

**Important**: Caches are per-process, not shared across workers.

- Each worker process (e.g., `uvicorn --workers 4`) has its own memory space
- Cache memory multiplies with worker count
- Cache hit rates are per-worker (no shared cache across workers)
- For distributed caching, consider Redis (see "Further Optimization Opportunities")

## Monitoring Performance

### Key Metrics to Monitor

1. **Response Time**:
   - Average response time should be < 100ms
   - 95th percentile should be < 200ms
   - 99th percentile should be < 500ms

2. **Cache Hit Rates**:
   - BIN cache hit rate (should be high for common BINs)
   - Person/Faker cache usage (should be 100% after warmup)

3. **Concurrent Request Handling**:
   - Monitor for lock contention in identity tracker
   - Check for memory leaks in caches

### Logging

Add performance logging using monotonic clocks for accurate latency measurement:
```python
import time

start = time.perf_counter()
result = generate_python_fields(iso_code)
elapsed_ms = (time.perf_counter() - start) * 1000
logger.debug("Profile generation took %.2fms", elapsed_ms)
```

**Why `time.perf_counter()`?**
- Monotonic clock (not affected by system clock adjustments)
- Highest available resolution
- Recommended for measuring elapsed time

### Cache Observability

Add simple counters to verify cache effectiveness:

```python
# Example: Add to cache functions
_cache_hits = 0
_cache_misses = 0

def _get_cached_person(locale):
    global _cache_hits, _cache_misses
    if locale in _person_cache:
        _cache_hits += 1
        return _person_cache[locale]
    _cache_misses += 1
    # ... create and cache instance
```

Monitor:
- Cache hit/miss ratios
- Cache sizes (len(_person_cache), len(_faker_cache), etc.)
- Eviction count (if LRU eviction is added)

## Further Optimization Opportunities

### 1. Async Data Generation
**Current**: Synchronous data generation
**Clarification**: Async helps only if generation involves I/O (database, network calls). 
**Reality**: Most generators are CPU-bound (random number generation, string manipulation)
**Potential**: 
- For I/O-bound operations: Convert to async
- For CPU-heavy workloads: Consider multiprocessing or optimizing hot paths
**Impact**: Async won't reduce compute time for CPU-bound work, but improves scheduling around I/O

### 2. Connection Pooling
**Current**: Direct library calls
**Potential**: Pool connections for external services (if any)
**Impact**: Reduced connection overhead

### 3. Response Compression
**Current**: JSON responses uncompressed
**Potential**: Enable gzip compression in FastAPI
**Impact**: Reduced bandwidth, faster transfers

### 4. Database Caching (if applicable)
**Current**: In-memory caches
**Potential**: Redis for distributed caching
**Impact**: Shared cache across multiple instances

### 5. Rate Limiting
**Current**: No rate limiting
**Potential**: Add rate limiting per IP/user
**Impact**: Prevents abuse, ensures fair resource usage

## Testing Performance

### Load Testing

Use tools like `locust` or `wrk` to test with 100 concurrent users:

```bash
# Install locust
pip install locust

# Run load test
locust -f load_test.py --users 100 --spawn-rate 10
```

### Benchmarking

```python
import time
from statistics import mean, stdev

def benchmark_profile_generation():
    """Benchmark profile generation performance using monotonic clock."""
    # Warm up: throw away initial samples (cache population, JIT, etc.)
    for _ in range(10):
        generate_python_fields("US")
    
    # Actual benchmark: use enough samples for meaningful percentiles
    times = []
    for _ in range(500):  # Hundreds+ samples for reliable p95/p99
        start = time.perf_counter()
        generate_python_fields("US")
        elapsed = time.perf_counter() - start
        times.append(elapsed * 1000)  # Convert to milliseconds
    
    times_sorted = sorted(times)
    print(f"Average: {mean(times):.2f}ms")
    print(f"Std Dev: {stdev(times):.2f}ms")
    print(f"Min: {min(times):.2f}ms")
    print(f"Max: {max(times):.2f}ms")
    print(f"P95: {times_sorted[int(len(times_sorted) * 0.95)]:.2f}ms")
    print(f"P99: {times_sorted[int(len(times_sorted) * 0.99)]:.2f}ms")
    
    # Record end-to-end latency separately from microbenchmarks
    # (API endpoint timing includes network, serialization, etc.)
```

## Configuration

### Cache Sizes

**Current State**: Cache sizes are unbounded. This is acceptable for controlled inputs (locales are limited), but BIN cache can grow with user input.

**Production Recommendation**: For internet-facing endpoints, implement bounded caches to prevent OOM:

```python
# Option 1: Use functools.lru_cache for locale factories
from functools import lru_cache

@lru_cache(maxsize=200)  # Limit to 200 locales (more than enough)
def _get_cached_person(locale):
    if not MIMESIS_AVAILABLE or Person is None:
        return None
    try:
        return Person(locale)
    except Exception:
        return None

# Option 2: Manual size cap for BIN cache with LRU eviction
from collections import OrderedDict

_MAX_BIN_CACHE_SIZE = 10000  # Keep last 10k BIN lookups

def _get_bin_info_cached(bin_prefix: str) -> Dict[str, str]:
    """Get BIN info with LRU cache eviction."""
    if bin_prefix in _bin_info_cache:
        # Move to end (most recently used)
        _bin_info_cache.move_to_end(bin_prefix)
        return _bin_info_cache[bin_prefix]
    
    bin_info = get_bin_info(bin_prefix)
    
    # Add to cache, evict oldest if at capacity
    _bin_info_cache[bin_prefix] = bin_info
    if len(_bin_info_cache) > _MAX_BIN_CACHE_SIZE:
        _bin_info_cache.popitem(last=False)  # Remove oldest
    
    return bin_info
```

**When to Add Bounds**:
- BIN cache: If you see memory growth from many unique BIN queries
- Locale caches: Usually not needed (limited set of locales), but add if memory is constrained
- Monitor cache sizes in production and set bounds based on actual usage patterns

### Environment Variables

No environment variables needed for caching. All optimizations are automatic.

## Troubleshooting

### High Memory Usage
- Check cache sizes
- Consider limiting cache sizes with LRU eviction
- Monitor for memory leaks

### Slow Response Times
- Check cache hit rates
- Profile code to find bottlenecks
- Verify FastAPI is using async properly

### Lock Contention
- Monitor identity tracker lock usage
- Consider per-request tracker instances
- Use contextvars for async isolation

## Best Practices

1. **Warm up caches**: First requests may be slower
2. **Monitor cache sizes**: Prevent unbounded growth
3. **Profile regularly**: Identify new bottlenecks
4. **Test under load**: Verify optimizations work at scale
5. **Document changes**: Keep performance notes updated

