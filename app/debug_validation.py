#!/usr/bin/env python3
"""Debug validation failures for specific countries."""
import random
import sys

def debug_country(iso_code, seed):
    """Debug a specific country generator."""
    try:
        # Import the generator module
        module_name = f"data_generator.{iso_code.lower()}_generator"
        module = __import__(module_name, fromlist=[f"generate_{iso_code.lower()}_profile", f"_validate_{iso_code.lower()}_profile"])
        
        generate_func = getattr(module, f"generate_{iso_code.lower()}_profile")
        validate_func = getattr(module, f"_validate_{iso_code.lower()}_profile")
        
        # Generate profile
        random.seed(seed)
        profile = generate_func(seed=seed)
        
        # Show profile
        print(f"\n{iso_code} seed={seed} Profile:")
        for k, v in sorted(profile.items()):
            print(f"  {k}: {v!r}")
        
        # Validate
        result = validate_func(profile)
        print(f"\nValidation result: {result}")
        
        if not result:
            print("\n❌ Validation failed - checking each rule manually...")
            # Try to identify which rule fails by checking common validations
            from datetime import datetime, date
            import re
            
            # Check common rules
            full_name = str(profile.get("full_name", "")).strip()
            print(f"  Full name length: {len(full_name)} (value: {full_name!r})")
            
            phone = str(profile.get("phone", "")).strip()
            print(f"  Phone: {phone!r}")
            
            birthday = str(profile.get("birthday", ""))
            print(f"  Birthday: {birthday!r}")
            
            city = str(profile.get("city", ""))
            state = str(profile.get("state_or_region", ""))
            print(f"  City: {city!r}, State: {state!r}")
            
        return result
        
    except Exception as e:
        print(f"❌ Error: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python debug_validation.py <ISO_CODE> <SEED>")
        sys.exit(1)
    
    iso = sys.argv[1].upper()
    seed = int(sys.argv[2])
    debug_country(iso, seed)

