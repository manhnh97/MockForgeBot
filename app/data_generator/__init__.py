"""
Data generator package for creating fake user profiles.
Organized by country-specific modules for better maintainability.
"""
import random
from typing import Dict, Any

from .base import COUNTRY_LOOKUP

# Import common functions
from .base import (
    get_country_name,
    get_supported_countries,
    is_valid_country_code,
    generate_full_name,
    generate_gender,
    generate_birthday,
    generate_birthday_with_rng,
    validate_birthday,
    generate_email_from_name,
    generate_street_address,
    generate_postal_code,
    generate_phone,
    generate_phone_with_validation,
    generate_credit_card_number,
    generate_expiry_date,
    generate_cvv,
    get_bin_info,
    get_bin_info_cached,
    generate_state_or_region,
    generate_city_with_state,
    generate_city,
    generate_postal_code_and_city,
    generate_postal_code_with_validation,
)

# Import country-specific generators
from .us_generator import (
    generate_us_profile,
    US_STATE_ZIP_RANGES,
    US_STATE_AREA_CODES,  # Alias for US_AREA_CODES
    US_STATE_ABBREVIATIONS,
)

from .vn_generator import (
    generate_vn_profile,
    VN_PROVINCE_POSTAL_RANGES,
)

from .kr_generator import (
    generate_kr_profile,
    KR_ZIP_RANGES,
)

from .es_generator import (
    generate_es_profile,
    ES_AUTONOMOUS_COMMUNITY_POSTAL_RANGES,
)

from .tr_generator import (
    generate_tr_profile,
    TR_PROVINCE_POSTAL_RANGES,
)

from .jp_generator import (
    generate_jp_profile,
)

from .gb_generator import (
    generate_gb_profile,
    GB_POSTCODE_AREAS,
)

from .sg_generator import (
    generate_sg_profile,
    SG_POSTAL_RANGES,
)

from .in_generator import (
    generate_in_profile,
    IN_PIN_RANGES,
)

from .my_generator import (
    generate_my_profile,
    MY_POSTCODE_RANGES,
)

from .hu_generator import (
    generate_hu_profile,
    HU_POSTCODE_RANGES,
)

from .bd_generator import (
    generate_bd_profile,
    BD_POSTCODE_RANGES,
)

from .au_generator import (
    generate_au_profile,
    AU_POSTCODE_RANGES,
)

from .fr_generator import (
    generate_fr_profile,
    FR_POSTCODE_RANGES,
)

from .de_generator import (
    generate_de_profile,
    DE_POSTCODE_RANGES,
)

from .at_generator import (
    generate_at_profile,
    AT_POSTCODE_RANGES,
)

from .cz_generator import (
    generate_cz_profile,
    CZ_POSTCODE_RANGES,
)

from .cn_generator import (
    generate_cn_profile,
    CN_POSTCODE_RANGES,
)

from .hk_generator import (
    generate_hk_profile,
    HK_POSTCODE_RANGES,
)

from .tw_generator import (
    generate_tw_profile,
    TW_POSTCODE_PREFIXES,
)

from .gp_generator import (
    generate_gp_profile,
    GP_POSTCODE_RANGES,
)

from .ca_generator import (
    generate_ca_profile,
    CA_POSTCODE_PREFIXES,
)

from .cy_generator import (
    generate_cy_profile,
    CY_POSTCODE_RANGES,
)

from .cl_generator import (
    generate_cl_profile,
    CL_POSTCODE_RANGES,
)

from .br_generator import (
    generate_br_profile,
    BR_CEP_RANGES,
)

from .mx_generator import (
    generate_mx_profile,
    MX_CP_RANGES,
)

from .it_generator import (
    generate_it_profile,
    IT_CAP_RANGES,
)

from .nl_generator import (
    generate_nl_profile,
    NL_POSTCODE_RANGES,
)

from .ph_generator import (
    generate_ph_profile,
    PH_ZIP_RANGES,
)

from .th_generator import (
    generate_th_profile,
    TH_POSTCODE_RANGES,
)

from .pt_generator import (
    generate_pt_profile,
    PT_POSTCODE_RANGES,
)

from .pl_generator import (
    generate_pl_profile,
    PL_POSTCODE_RANGES,
)

from .se_generator import (
    generate_se_profile,
    SE_POSTCODE_RANGES,
)

from .nz_generator import (
    generate_nz_profile,
    NZ_POSTCODE_RANGES,
)

from .ie_generator import (
    generate_ie_profile,
    IE_EIRCODE_RANGES,
)

from .sa_generator import (
    generate_sa_profile,
    SA_POSTCODE_RANGES,
)

from .ae_generator import (
    generate_ae_profile,
    AE_POSTCODE_RANGES,
)

from .id_generator import (
    generate_id_profile,
    ID_POSTCODE_RANGES,
)

from .pk_generator import (
    generate_pk_profile,
    PK_POSTCODE_RANGES,
)

from .af_generator import (
    generate_af_profile,
    AF_POSTCODE_RANGES,
)

from .ir_generator import (
    generate_ir_profile,
    IR_POSTCODE_RANGES,
)

from .iq_generator import (
    generate_iq_profile,
    IQ_POSTCODE_RANGES,
)

from .is_generator import (
    generate_is_profile,
    IS_POSTCODE_RANGES,
)

from .ng_generator import (
    generate_ng_profile,
    NG_POSTCODE_RANGES,
)

from .om_generator import (
    generate_om_profile,
    OM_POSTCODE_RANGES,
)

from .lb_generator import (
    generate_lb_profile,
    LB_POSTCODE_RANGES,
)

from .bm_generator import (
    generate_bm_profile,
    BM_POSTCODE_RANGES,
)

from .mw_generator import (
    generate_mw_profile,
    MW_POSTCODE_RANGES,
)

from .jo_generator import (
    generate_jo_profile,
    JO_POSTCODE_RANGES,
)

from .ye_generator import (
    generate_ye_profile,
    YE_POSTCODE_RANGES,
)

from .mv_generator import (
    generate_mv_profile,
    MV_POSTCODE_RANGES,
)

from .be_generator import (
    generate_be_profile,
    BE_POSTCODE_RANGES,
)

from .mt_generator import (
    generate_mt_profile,
    MT_POSTCODE_RANGES,
)

from .zw_generator import (
    generate_zw_profile,
    ZW_POSTCODE_RANGES,
)

from .sn_generator import (
    generate_sn_profile,
    SN_POSTCODE_RANGES,
)

from .ml_generator import (
    generate_ml_profile,
    ML_POSTCODE_RANGES,
)

from .tg_generator import (
    generate_tg_profile,
    TG_POSTCODE_RANGES,
)

from .bz_generator import (
    generate_bz_profile,
    BZ_POSTCODE_RANGES,
)

from .lu_generator import (
    generate_lu_profile,
    LU_POSTCODE_RANGES,
)

from .mz_generator import (
    generate_mz_profile,
    MZ_POSTCODE_RANGES,
)

from .na_generator import (
    generate_na_profile,
    NA_POSTCODE_RANGES,
)

from .bn_generator import (
    generate_bn_profile,
    BN_POSTCODE_RANGES,
)

from .bt_generator import (
    generate_bt_profile,
    BT_POSTCODE_RANGES,
)

from .hr_generator import (
    generate_hr_profile,
    HR_POSTCODE_RANGES,
)

from .uz_generator import (
    generate_uz_profile,
    UZ_POSTCODE_RANGES,
)

from .si_generator import (
    generate_si_profile,
    SI_POSTCODE_RANGES,
)

from .ug_generator import (
    generate_ug_profile,
    UG_POSTCODE_RANGES,
)

from .kz_generator import (
    generate_kz_profile,
    KZ_POSTCODE_RANGES,
)

from .gt_generator import (
    generate_gt_profile,
    GT_POSTCODE_RANGES,
)

from .sd_generator import (
    generate_sd_profile,
    SD_POSTCODE_RANGES,
)

from .gh_generator import (
    generate_gh_profile,
    GH_POSTCODE_RANGES,
)

from .ad_generator import (
    generate_ad_profile,
    AD_POSTCODE_RANGES,
)

from .al_generator import (
    generate_al_profile,
    AL_POSTCODE_RANGES,
)

from .mc_generator import (
    generate_mc_profile,
    MC_POSTCODE_RANGES,
)

from .tv_generator import (
    generate_tv_profile,
    TV_POSTCODE_RANGES,
)

from .zm_generator import (
    generate_zm_profile,
    ZM_POSTCODE_RANGES,
)

from .lt_generator import (
    generate_lt_profile,
    LT_POSTCODE_RANGES,
)

from .lv_generator import (
    generate_lv_profile,
    LV_POSTCODE_RANGES,
)

from .md_generator import (
    generate_md_profile,
    MD_POSTCODE_RANGES,
)

from .ss_generator import (
    generate_ss_profile,
    SS_POSTCODE_RANGES,
)

from .mm_generator import (
    generate_mm_profile,
    MM_POSTCODE_RANGES,
)

from .gr_generator import (
    generate_gr_profile,
    GR_POSTCODE_RANGES,
)

from .ua_generator import (
    generate_ua_profile,
    UA_POSTCODE_RANGES,
)

from .dz_generator import (
    generate_dz_profile,
    DZ_POSTCODE_RANGES,
)

from .ge_generator import (
    generate_ge_profile,
    GE_POSTCODE_RANGES,
)

# Module-level generator map for performance (created once, not on every call)
_GENERATOR_MAP = {
    "US": generate_us_profile,
    "VN": generate_vn_profile,
    "KR": generate_kr_profile,
    "ES": generate_es_profile,
    "TR": generate_tr_profile,
    "JP": generate_jp_profile,
    "GB": generate_gb_profile,
    "SG": generate_sg_profile,
    "IN": generate_in_profile,
    "MY": generate_my_profile,
    "HU": generate_hu_profile,
    "BD": generate_bd_profile,
    "AU": generate_au_profile,
    "FR": generate_fr_profile,
    "DE": generate_de_profile,
    "AT": generate_at_profile,
    "CZ": generate_cz_profile,
    "CN": generate_cn_profile,
    "HK": generate_hk_profile,
    "TW": generate_tw_profile,
    "GP": generate_gp_profile,
    "CA": generate_ca_profile,
    "CY": generate_cy_profile,
    "CL": generate_cl_profile,
    "BR": generate_br_profile,
    "MX": generate_mx_profile,
    "IT": generate_it_profile,
    "NL": generate_nl_profile,
    "PH": generate_ph_profile,
    "TH": generate_th_profile,
    "PT": generate_pt_profile,
    "PL": generate_pl_profile,
    "SE": generate_se_profile,
    "NZ": generate_nz_profile,
    "IE": generate_ie_profile,
    "SA": generate_sa_profile,
    "AE": generate_ae_profile,
    "ID": generate_id_profile,
    "PK": generate_pk_profile,
    "AF": generate_af_profile,
    "IR": generate_ir_profile,
    "IQ": generate_iq_profile,
    "IS": generate_is_profile,
    "NG": generate_ng_profile,
    "OM": generate_om_profile,
    "LB": generate_lb_profile,
    "BM": generate_bm_profile,
    "MW": generate_mw_profile,
    "JO": generate_jo_profile,
    "YE": generate_ye_profile,
    "MV": generate_mv_profile,
    "BE": generate_be_profile,
    "LU": generate_lu_profile,
    "MT": generate_mt_profile,
    "ZW": generate_zw_profile,
    "SN": generate_sn_profile,
    "ML": generate_ml_profile,
    "TG": generate_tg_profile,
    "BZ": generate_bz_profile,
    "MZ": generate_mz_profile,
    "NA": generate_na_profile,
    "BN": generate_bn_profile,
    "BT": generate_bt_profile,
    "HR": generate_hr_profile,
    "UZ": generate_uz_profile,
    "SI": generate_si_profile,
    "UG": generate_ug_profile,
    "KZ": generate_kz_profile,
    "GT": generate_gt_profile,
    "SD": generate_sd_profile,
    "GH": generate_gh_profile,
    "AD": generate_ad_profile,
    "AL": generate_al_profile,
    "MC": generate_mc_profile,
    "TV": generate_tv_profile,
    "ZM": generate_zm_profile,
    "LT": generate_lt_profile,
    "LV": generate_lv_profile,
    "MD": generate_md_profile,
    "SS": generate_ss_profile,
    "MM": generate_mm_profile,
    "GR": generate_gr_profile,
    "UA": generate_ua_profile,
    "DZ": generate_dz_profile,
    "GE": generate_ge_profile,
}

def _phone_matches_country(phone: str, iso_code: str) -> bool:
    """True when the number is valid and belongs to this country."""
    if not phone or phone in ("N/A", "NA"):
        return False
    try:
        import phonenumbers
    except Exception:
        return True
    try:
        parsed = phonenumbers.parse(str(phone), None)
    except Exception:
        return False
    from data.phone_formats import _PARENT_REGION
    region = phonenumbers.region_code_for_number(parsed)
    iso = iso_code.upper()
    return phonenumbers.is_valid_number(parsed) and region in (iso, _PARENT_REGION.get(iso))


def _ensure_realistic_phone(iso_code: str, profile: Dict[str, Any]) -> Dict[str, Any]:
    """Replace a dedicated generator's phone when it is not a real number for that country."""
    phone = str(profile.get("phone") or "")
    if _phone_matches_country(phone, iso_code):
        return profile
    from data.phone_formats import generate_realistic_phone
    realistic = generate_realistic_phone(iso_code)
    if realistic:
        profile["phone"] = realistic
    return profile


# Main entry point
def generate_python_fields(iso_code: str) -> Dict[str, Any]:
    """
    Generate Python-based fields for a user profile.
    Supports all ISO 3166-1 alpha-2 country codes.
    Routes to country-specific generators for US, VN, KR, ES, TR, JP, GB, SG, IN, MY, HU, BD, AU, FR, DE, CZ, CN, HK, TW, GP, CA, CY, CL, BR, MX, IT, NL, PH, TH, PT, PL, SE, NZ, IE, SA, AE, ID, PK, AF, IR, IQ, IS, NG, OM, LB, BM, MW, JO, YE, MV, BE, LU, MT, ZW, SN, ML, TG, BZ, MZ, NA, BN, BT, HR, UZ, SI, UG, KZ, GT, SD, GH, AD, AL, MC, TV, ZM, LT, LV, MD, SS, MM, GR, UA, DZ, and GE.
    Uses generic generator for all other countries.
    
    Args:
        iso_code: ISO 3166-1 alpha-2 country code (e.g., "US", "VN", "FR", "JP")
    
    Returns:
        Dictionary containing generated profile fields:
        - country_iso_code: ISO country code
        - country_name: Full country name
        - full_name: Generated full name
        - city: City name
        - state_or_region: State/region/province name
        - gender: Gender (male/female)
        - birthday: Birthday in YYYY-MM-DD format
        - phone: Phone number (validated)
        - street_address: Street address
        - postal_code: Postal/ZIP code
    
    Raises:
        AssertionError: If iso_code is not a valid ISO 3166-1 alpha-2 code
    """
    iso_upper = iso_code.upper()
    
    # Validate country code exists
    if iso_upper not in COUNTRY_LOOKUP:
        raise ValueError(f"Invalid ISO 3166-1 alpha-2 country code: {iso_code}")
    
    # Route to country-specific generators using pre-built dictionary mapping (module-level for performance)
    generator = _GENERATOR_MAP.get(iso_upper)
    """
    Generate Python-based fields for a user profile.
    Supports all ISO 3166-1 alpha-2 country codes.
    Routes to country-specific generators for US, VN, KR, ES, TR, JP, GB, SG, IN, MY, HU, BD, AU, FR, DE, CZ, CN, HK, TW, GP, CA, CY, CL, BR, MX, IT, NL, PH, TH, PT, PL, SE, NZ, IE, SA, AE, ID, PK, AF, IR, IQ, IS, NG, OM, LB, BM, MW, JO, YE, MV, BE, LU, MT, ZW, SN, ML, TG, BZ, MZ, NA, BN, BT, HR, UZ, SI, UG, KZ, GT, SD, GH, AD, AL, MC, TV, ZM, LT, LV, MD, SS, MM, GR, UA, DZ, and GE.
    Uses generic generator for all other countries.
    
    Args:
        iso_code: ISO 3166-1 alpha-2 country code (e.g., "US", "VN", "FR", "JP")
    
    Returns:
        Dictionary containing generated profile fields:
        - country_iso_code: ISO country code
        - country_name: Full country name
        - city: City name
        - state_or_region: State/region/province name
        - gender: Gender (male/female)
        - birthday: Birthday in YYYY-MM-DD format
        - phone: Phone number (validated)
        - street_address: Street address
        - postal_code: Postal/ZIP code
    
    Raises:
        AssertionError: If iso_code is not a valid ISO 3166-1 alpha-2 code
    """
    iso_upper = iso_code.upper()
    
    # Validate country code exists
    if iso_upper not in COUNTRY_LOOKUP:
        raise ValueError(f"Invalid ISO 3166-1 alpha-2 country code: {iso_code}")
    
    # Route to country-specific generators using pre-built dictionary mapping
    generator = _GENERATOR_MAP.get(iso_upper)
    if generator:
        profile = generator()
        return _ensure_realistic_phone(iso_upper, profile)
    
    # Generic generator for all other countries (supports all ISO 3166-1 alpha-2 codes)
    return _generate_generic_profile(iso_code)

def _generate_generic_profile(iso_code: str) -> Dict[str, Any]:
    """
    Generate profile for countries other than US and VN.
    Supports all ISO 3166-1 alpha-2 country codes with intelligent locale mapping.
    
    Args:
        iso_code: ISO 3166-1 alpha-2 country code
    
    Returns:
        Dictionary containing generated profile fields
    """
    # Generate name with gender to ensure consistency
    initial_gender = random.choice(["male", "female"])
    full_name, inferred_gender = generate_full_name(iso_code, gender=initial_gender)
    gender = inferred_gender
    
    # Generate state/region first
    state_name = generate_state_or_region(iso_code)
    
    # Generate postal code and city together to ensure they match
    postal_code, city = generate_postal_code_and_city(iso_code, state_name)
    
    # Generate phone number validated with phonenumbers.
    # Uninhabited territories have no calling code.
    phone = generate_phone_with_validation(iso_code) or "N/A"
    
    # Generate street address
    street_address = generate_street_address(iso_code)
    
    return {
        "country_iso_code": iso_code,
        "country_name": get_country_name(iso_code),
        "full_name": full_name,
        "city": city,
        "state_or_region": state_name,
        "gender": gender,
        "birthday": generate_birthday(),
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }

# Export all public functions and constants
# Organized by category for easier maintenance

# Main entry point
__all__ = [
    # Main generator function
    'generate_python_fields',
    
    # Base utility functions
    'generate_full_name',
    'generate_gender',
    'generate_birthday',
    'generate_birthday_with_rng',
    'validate_birthday',
    'generate_email_from_name',
    'generate_street_address',
    'generate_postal_code',
    'generate_city',
    'generate_city_with_state',
    'generate_postal_code_and_city',
    'generate_postal_code_with_validation',
    'generate_phone',
    'generate_phone_with_validation',
    'generate_credit_card_number',
    'generate_expiry_date',
    'generate_cvv',
    'get_bin_info',
    'get_bin_info_cached',
    'get_country_name',
    'get_supported_countries',
    'is_valid_country_code',
    
    # Country-specific profile generators (alphabetically)
    'generate_ad_profile',
    'generate_ae_profile',
    'generate_af_profile',
    'generate_al_profile',
    'generate_at_profile',
    'generate_au_profile',
    'generate_bd_profile',
    'generate_be_profile',
    'generate_bm_profile',
    'generate_bn_profile',
    'generate_br_profile',
    'generate_bt_profile',
    'generate_bz_profile',
    'generate_ca_profile',
    'generate_cl_profile',
    'generate_cn_profile',
    'generate_cz_profile',
    'generate_de_profile',
    'generate_dz_profile',
    'generate_es_profile',
    'generate_fr_profile',
    'generate_gb_profile',
    'generate_ge_profile',
    'generate_gh_profile',
    'generate_gp_profile',
    'generate_gr_profile',
    'generate_gt_profile',
    'generate_hk_profile',
    'generate_hr_profile',
    'generate_hu_profile',
    'generate_id_profile',
    'generate_in_profile',
    'generate_iq_profile',
    'generate_ir_profile',
    'generate_is_profile',
    'generate_it_profile',
    'generate_jp_profile',
    'generate_jo_profile',
    'generate_kr_profile',
    'generate_kz_profile',
    'generate_lb_profile',
    'generate_lu_profile',
    'generate_lv_profile',
    'generate_mc_profile',
    'generate_md_profile',
    'generate_ml_profile',
    'generate_mm_profile',
    'generate_mt_profile',
    'generate_mv_profile',
    'generate_mw_profile',
    'generate_mx_profile',
    'generate_mz_profile',
    'generate_my_profile',
    'generate_na_profile',
    'generate_ng_profile',
    'generate_nl_profile',
    'generate_nz_profile',
    'generate_om_profile',
    'generate_pk_profile',
    'generate_ph_profile',
    'generate_pl_profile',
    'generate_pt_profile',
    'generate_sa_profile',
    'generate_sb_profile',
    'generate_sd_profile',
    'generate_se_profile',
    'generate_sg_profile',
    'generate_si_profile',
    'generate_sn_profile',
    'generate_ss_profile',
    'generate_th_profile',
    'generate_tg_profile',
    'generate_tr_profile',
    'generate_tv_profile',
    'generate_tw_profile',
    'generate_ua_profile',
    'generate_ug_profile',
    'generate_us_profile',
    'generate_uz_profile',
    'generate_vn_profile',
    'generate_ye_profile',
    'generate_zm_profile',
    'generate_zw_profile',
    
    # Country-specific constants (alphabetically)
    'AD_POSTCODE_RANGES',
    'AE_POSTCODE_RANGES',
    'AF_POSTCODE_RANGES',
    'AL_POSTCODE_RANGES',
    'AT_POSTCODE_RANGES',
    'AU_POSTCODE_RANGES',
    'BD_POSTCODE_RANGES',
    'BE_POSTCODE_RANGES',
    'BM_POSTCODE_RANGES',
    'BN_POSTCODE_RANGES',
    'BR_CEP_RANGES',
    'BT_POSTCODE_RANGES',
    'BZ_POSTCODE_RANGES',
    'CA_POSTCODE_PREFIXES',
    'CL_POSTCODE_RANGES',
    'CN_POSTCODE_RANGES',
    'CY_POSTCODE_RANGES',
    'CZ_POSTCODE_RANGES',
    'DE_POSTCODE_RANGES',
    'DZ_POSTCODE_RANGES',
    'ES_AUTONOMOUS_COMMUNITY_POSTAL_RANGES',
    'FR_POSTCODE_RANGES',
    'GB_POSTCODE_AREAS',
    'GE_POSTCODE_RANGES',
    'GH_POSTCODE_RANGES',
    'GP_POSTCODE_RANGES',
    'IE_EIRCODE_RANGES',
    'GR_POSTCODE_RANGES',
    'GT_POSTCODE_RANGES',
    'HK_POSTCODE_RANGES',
    'HR_POSTCODE_RANGES',
    'HU_POSTCODE_RANGES',
    'ID_POSTCODE_RANGES',
    'IN_PIN_RANGES',
    'IQ_POSTCODE_RANGES',
    'IR_POSTCODE_RANGES',
    'IS_POSTCODE_RANGES',
    'IT_CAP_RANGES',
    'JO_POSTCODE_RANGES',
    'KR_ZIP_RANGES',
    'KZ_POSTCODE_RANGES',
    'LB_POSTCODE_RANGES',
    'LT_POSTCODE_RANGES',
    'LU_POSTCODE_RANGES',
    'LV_POSTCODE_RANGES',
    'MC_POSTCODE_RANGES',
    'MD_POSTCODE_RANGES',
    'ML_POSTCODE_RANGES',
    'MM_POSTCODE_RANGES',
    'MT_POSTCODE_RANGES',
    'MV_POSTCODE_RANGES',
    'MW_POSTCODE_RANGES',
    'MX_CP_RANGES',
    'MZ_POSTCODE_RANGES',
    'MY_POSTCODE_RANGES',
    'NA_POSTCODE_RANGES',
    'NG_POSTCODE_RANGES',
    'NL_POSTCODE_RANGES',
    'NZ_POSTCODE_RANGES',
    'OM_POSTCODE_RANGES',
    'PK_POSTCODE_RANGES',
    'PH_ZIP_RANGES',
    'PL_POSTCODE_RANGES',
    'PT_POSTCODE_RANGES',
    'SA_POSTCODE_RANGES',
    'SD_POSTCODE_RANGES',
    'SE_POSTCODE_RANGES',
    'SG_POSTAL_RANGES',
    'SI_POSTCODE_RANGES',
    'SN_POSTCODE_RANGES',
    'SS_POSTCODE_RANGES',
    'TH_POSTCODE_RANGES',
    'TG_POSTCODE_RANGES',
    'TR_PROVINCE_POSTAL_RANGES',
    'TW_POSTCODE_PREFIXES',
    'TV_POSTCODE_RANGES',
    'UA_POSTCODE_RANGES',
    'UG_POSTCODE_RANGES',
    'US_STATE_ABBREVIATIONS',
    'US_STATE_AREA_CODES',
    'US_STATE_ZIP_RANGES',
    'UZ_POSTCODE_RANGES',
    'VN_PROVINCE_POSTAL_RANGES',
    'YE_POSTCODE_RANGES',
    'ZM_POSTCODE_RANGES',
    'ZW_POSTCODE_RANGES',
]

