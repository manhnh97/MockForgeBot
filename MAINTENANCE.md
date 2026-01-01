# Maintenance Guide

This document provides guidelines for maintaining the MockForgeBot repository.

## Repository Cleanup Checklist

### Regular Maintenance Tasks

#### Weekly
- [ ] Check for and remove old log files in `app/logs/`
- [ ] Verify `.gitignore` is working (no unwanted files committed)
- [ ] Review and clean up any temporary files

#### Monthly
- [ ] Review TODO/FIXME comments in code
- [ ] Update dependencies in `requirements.txt`
- [ ] Review and update documentation
- [ ] Check for duplicate code patterns

#### Before Releases
- [ ] Remove all `__pycache__` directories
- [ ] Remove all `.pyc` files
- [ ] Remove session files (`*.session`)
- [ ] Remove log files
- [ ] Verify `.gitignore` includes all necessary patterns
- [ ] Run linter and fix issues
- [ ] Update version numbers
- [ ] Update CHANGELOG if applicable

## File Organization

### Files to Keep Clean

1. **Session Files** (`*.session`)
   - Location: `app/*.session`
   - Action: Should be in `.gitignore` (already configured)
   - These are user-specific Telegram session files

2. **Log Files** (`*.log`)
   - Location: `app/logs/`
   - Action: Should be in `.gitignore` (already configured)
   - Clean up old logs regularly

3. **Python Cache** (`__pycache__/`, `*.pyc`)
   - Location: Throughout the repository
   - Action: Should be in `.gitignore` (already configured)
   - Automatically regenerated, never commit

4. **Environment Files** (`.env`, `.env.local`)
   - Location: Root directory
   - Action: Should be in `.gitignore` (already configured)
   - Contains sensitive credentials

## Code Organization

### Adding a New Country Generator

1. Create `app/data_generator/{country_code}_generator.py`
2. Follow the pattern from existing generators:
   - Import statements at top (PEP 8 order)
   - Administrative hierarchy data structure
   - Helper functions (`_generate_XX_*`, `_validate_XX_profile`)
   - Main function (`generate_XX_profile`)
3. Add to `app/data_generator/__init__.py`:
   - Import statement in country-specific section
   - Add to `_GENERATOR_MAP` dictionary
   - Add to `__all__` list (alphabetically)
4. Export constants if applicable (e.g., `XX_POSTCODE_RANGES`)

### Import Organization

Follow PEP 8 import order:
1. Standard library imports (alphabetically)
2. Third-party imports
3. Local application imports

Example:
```python
import random
import re
from datetime import date
from typing import Dict, Any

import pycountry

from .base import get_country_name
```

### Constants Organization

- Module-level constants: `UPPER_SNAKE_CASE`
- Private constants: `_PRIVATE_CONSTANT`
- Group related constants together
- Add docstrings for complex constants

## Common Patterns

### Country Generator Template

```python
"""
{Country Name} ({ISO Code}) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing regions/cities/streets)
- City/Street -> exact postal code
- Deterministic via seed (same seed => same output)
"""
import random
import re
from datetime import date
from typing import Dict, Any, Optional

from .base import get_country_name

# Administrative hierarchy
{ISO}_ADMIN: Dict[str, Dict[str, Any]] = {
    # ... data structure
}

def _generate_{iso}_phone(rng: random.Random) -> str:
    """Generate phone number."""
    # ... implementation

def _generate_{iso}_name(rng: random.Random, gender: str) -> str:
    """Generate name."""
    # ... implementation

def _generate_{iso}_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    """Generate date of birth."""
    # ... implementation

def _validate_{iso}_profile(profile: Dict[str, Any], today: Optional[date] = None) -> bool:
    """Validate generated profile."""
    # ... validation logic
    return True

def generate_{iso}_profile(seed: Optional[int] = None, today: Optional[date] = None) -> Dict[str, Any]:
    """Generate profile for {Country Name}."""
    rng = random.Random(seed)
    # ... generation logic
    return profile
```

## Testing

### Validation Testing
- Test all validation functions
- Test edge cases (empty strings, None, invalid formats)
- Test country-specific format requirements

### Deterministic Testing
- Use fixed seeds for reproducible tests
- Test that same seed produces same output
- Test with different reference dates

## Documentation

### Code Documentation
- Module docstrings describe purpose
- Function docstrings with Args/Returns/Raises
- Inline comments for complex logic
- Type hints for all functions

### Update Documentation When
- Adding new features
- Changing API endpoints
- Adding new countries
- Changing configuration options

## Git Workflow

### Before Committing
1. Remove temporary files
2. Remove cache files (`find . -type d -name __pycache__ -exec rm -r {} +`)
3. Check `.gitignore` is working
4. Run linter
5. Test changes

### Commit Messages
- Use clear, descriptive messages
- Reference issue numbers if applicable
- Group related changes together

## Dependencies

### Updating Dependencies
1. Test in isolated environment first
2. Update `requirements.txt`
3. Test all functionality
4. Update documentation if API changes
5. Update Docker images if needed

### Optional Dependencies
- Document which features require optional dependencies
- Provide fallback behavior when optional deps unavailable
- Use try/except for optional imports

## Performance

### Optimization Opportunities
- Cache expensive operations
- Use generators for large datasets
- Profile before optimizing
- Document performance characteristics

## Security

### Best Practices
- Never commit `.env` files
- Never commit session files
- Never commit credentials
- Use environment variables for secrets
- Review dependencies for vulnerabilities

## Troubleshooting

### Common Issues

1. **Import Errors**
   - Check PYTHONPATH
   - Verify all dependencies installed
   - Check import paths (relative vs absolute)

2. **Validation Failures**
   - Check country-specific rules
   - Verify data format matches expectations
   - Check seed determinism

3. **Missing Data**
   - Verify country generator exists
   - Check `__init__.py` routing
   - Verify constants exported

## Resources

- [Coding Structure Documentation](./CODING_STRUCTURE.md)
- [API Documentation](./API.md)
- [Quick Start Guide](./API_QUICKSTART.md)
- [README](./README.md)

