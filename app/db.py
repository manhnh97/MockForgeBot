"""
Lightweight database helpers.
Currently used for BIN lookups; designed to be optional.
"""
import os
from typing import Optional, Dict, Mapping

try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
    PSYCOPG2_AVAILABLE = True
except ImportError:
    psycopg2 = None
    RealDictCursor = None
    PSYCOPG2_AVAILABLE = False


def _get_dsn() -> Optional[str]:
    """
    Read DATABASE_URL from environment.
    Example: postgresql://user:pass@host:5432/dbname
    """
    return os.getenv("DATABASE_URL")


def _normalize_bin_prefix(bin_prefix: str) -> Optional[str]:
    """Keep only digits and truncate to 6 digits."""
    digits = "".join(ch for ch in (bin_prefix or "") if ch.isdigit())[:6]
    return digits if len(digits) == 6 else None


def fetch_bin_info(bin_prefix: str) -> Optional[Dict[str, str]]:
    """
    Fetch BIN info from database.
    Returns None if no DB configured/available or BIN not found.
    """
    if not PSYCOPG2_AVAILABLE:
        return None

    dsn = _get_dsn()
    if not dsn:
        return None

    bin_prefix = _normalize_bin_prefix(bin_prefix)
    if not bin_prefix:
        return None

    try:
        with psycopg2.connect(dsn, cursor_factory=RealDictCursor) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT
                        bin_prefix,
                        type,
                        network,
                        bank,
                        country,
                        country_code,
                        updated_at
                    FROM bin_info
                    WHERE bin_prefix = %s
                    LIMIT 1
                    """,
                    (bin_prefix,),
                )
                row = cur.fetchone()
                return dict(row) if row else None
    except Exception:
        # Fail silently and fall back to in-memory BINs
        return None


def store_bin_info(bin_prefix: str, info: Mapping[str, str]) -> bool:
    """
    Insert or update BIN info in the database.

    This is a best-effort helper:
    - Returns False if psycopg2 is not available or DATABASE_URL is not set.
    - Uses a simple upsert on the `bin_info` table.

    Expected table schema (PostgreSQL):
        CREATE TABLE IF NOT EXISTS bin_info (
            bin_prefix   VARCHAR(16) PRIMARY KEY,
            type         VARCHAR(32),
            network      VARCHAR(64),
            bank         VARCHAR(255),
            country      VARCHAR(128),
            country_code VARCHAR(8),
            updated_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
        );
    """
    if not PSYCOPG2_AVAILABLE:
        return False

    dsn = _get_dsn()
    if not dsn:
        return False

    bin_prefix = _normalize_bin_prefix(bin_prefix)
    if not bin_prefix:
        return False

    # Extract fields with safe defaults
    bin_type = info.get("type") or ""
    network = info.get("network") or ""
    bank = info.get("bank") or ""
    country = info.get("country") or ""
    country_code = info.get("country_code") or ""
    # Optional explicit updated_at (e.g., from CSV); if missing/empty, DB will use NOW()
    updated_at = info.get("updated_at") or None

    try:
        with psycopg2.connect(dsn) as conn:
            with conn.cursor() as cur:
                _ensure_table(cur)
                cur.execute(
                    """
                    INSERT INTO bin_info (
                        bin_prefix,
                        type,
                        network,
                        bank,
                        country,
                        country_code,
                        updated_at
                    )
                    VALUES (
                        %s, %s, %s, %s, %s, %s,
                        COALESCE(%s::timestamptz, NOW())
                    )
                    ON CONFLICT (bin_prefix) DO UPDATE
                    SET
                        type = EXCLUDED.type,
                        network = EXCLUDED.network,
                        bank = EXCLUDED.bank,
                        country = EXCLUDED.country,
                        country_code = EXCLUDED.country_code,
                        updated_at = COALESCE(EXCLUDED.updated_at, NOW());
                    """,
                    (
                        bin_prefix,
                        bin_type,
                        network,
                        bank,
                        country,
                        country_code,
                        updated_at,
                    ),
                )
        return True
    except Exception:
        # Best-effort: swallow errors so callers can fall back to in-memory BINs
        return False


def delete_bin_info(bin_prefix: str) -> bool:
    """
    Delete BIN info by prefix.
    Returns True if a row was deleted, False otherwise or on failure.
    """
    if not PSYCOPG2_AVAILABLE:
        return False

    dsn = _get_dsn()
    if not dsn:
        return False

    bin_prefix = _normalize_bin_prefix(bin_prefix)
    if not bin_prefix:
        return False

    try:
        with psycopg2.connect(dsn) as conn:
            with conn.cursor() as cur:
                _ensure_table(cur)
                cur.execute("DELETE FROM bin_info WHERE bin_prefix = %s;", (bin_prefix,))
                return cur.rowcount > 0
    except Exception:
        return False


def _ensure_table(cur) -> None:
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS bin_info (
            bin_prefix   VARCHAR(16) PRIMARY KEY,
            type         VARCHAR(32),
            network      VARCHAR(64),
            bank         VARCHAR(255),
            country      VARCHAR(128),
            country_code VARCHAR(8),
            updated_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
        );
        """
    )
    # Backfill column if table already existed without updated_at
    cur.execute(
        """
        ALTER TABLE bin_info
        ADD COLUMN IF NOT EXISTS updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW();
        """
    )
