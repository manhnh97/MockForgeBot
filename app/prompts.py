AI_REQUIRED_KEYS = [
    "full_name",
    "city",
    "state_or_region"
]

def build_prompt(iso_code: str, country_name: str = None) -> str:
    if not country_name:
        import pycountry
        try:
            country = pycountry.countries.get(alpha_2=iso_code)
            country_name = country.name if country else iso_code
        except:
            country_name = iso_code
    
    examples = {
        "VN": '{"full_name": "Nguyen Van A", "city": "Hanoi", "state_or_region": "Hanoi"}',
        "US": '{"full_name": "Michael Johnson", "city": "New York", "state_or_region": "New York"}',
        "GB": '{"full_name": "James Wilson", "city": "London", "state_or_region": "England"}',
        "DE": '{"full_name": "Hans Mueller", "city": "Berlin", "state_or_region": "Berlin"}',
        "FR": '{"full_name": "Pierre Dubois", "city": "Paris", "state_or_region": "Île-de-France"}',
        "RU": '{"full_name": "Ivan Petrov", "city": "Moscow", "state_or_region": "Moscow Oblast"}',
        "JP": '{"full_name": "Tanaka Yuki", "city": "Tokyo", "state_or_region": "Tokyo"}',
        "AF": '{"full_name": "Ahmad Khan", "city": "Kabul", "state_or_region": "Kabul Province"}',
        "AL": '{"full_name": "Arben Hoxha", "city": "Tirana", "state_or_region": "Tirana County"}',
        "AS": '{"full_name": "Tuiasosopo Malae", "city": "Pago Pago", "state_or_region": "Eastern District"}',
        "AD": '{"full_name": "Joan Font", "city": "Andorra la Vella", "state_or_region": "Andorra la Vella"}',
        "AO": '{"full_name": "José dos Santos", "city": "Luanda", "state_or_region": "Luanda Province"}',
        "AW": '{"full_name": "Maria Croes", "city": "Oranjestad", "state_or_region": "Oranjestad"}',
        "AG": '{"full_name": "Michael Browne", "city": "Saint John\'s", "state_or_region": "Saint John Parish"}',
        "AI": '{"full_name": "John Hodge", "city": "The Valley", "state_or_region": "The Valley"}',
        "AQ": '{"full_name": "Robert Scott", "city": "McMurdo Station", "state_or_region": "Ross Dependency"}',
        "DZ": '{"full_name": "Ahmed Benali", "city": "Algiers", "state_or_region": "Algiers Province"}',
        "CI": '{"full_name": "Kouassi Yao", "city": "Abidjan", "state_or_region": "Lagunes Region"}',
        "UA": '{"full_name": "Oleksandr Petrov", "city": "Kyiv", "state_or_region": "Kyiv Oblast"}',
        "AM": '{"full_name": "Vardan Hakobyan", "city": "Yerevan", "state_or_region": "Yerevan"}',
        "BB": '{"full_name": "Michael Thompson", "city": "Bridgetown", "state_or_region": "Saint Michael"}',
        "KY": '{"full_name": "Sarah Johnson", "city": "George Town", "state_or_region": "Grand Cayman"}',
        "CO": '{"full_name": "Carlos Rodriguez", "city": "Bogotá", "state_or_region": "Cundinamarca"}',
        "PM": '{"full_name": "Jean Dupont", "city": "Saint-Pierre", "state_or_region": "Saint-Pierre"}',
        "TR": '{"full_name": "Mehmet Yılmaz", "city": "Istanbul", "state_or_region": "Istanbul"}',
        "UY": '{"full_name": "Carlos Silva", "city": "Montevideo", "state_or_region": "Montevideo"}',
        "PL": '{"full_name": "Marek Nowak", "city": "Warsaw", "state_or_region": "Mazovia"}',
        "MA": '{"full_name": "Ahmed Ben Ali", "city": "Casablanca", "state_or_region": "Casablanca-Settat"}',
        "MZ": '{"full_name": "Jose Santos", "city": "Maputo", "state_or_region": "Maputo Province"}',
        # More examples for better coverage
        "IT": '{"full_name": "Marco Rossi", "city": "Milan", "state_or_region": "Lombardy"}',
        "ES": '{"full_name": "Carlos García", "city": "Madrid", "state_or_region": "Madrid"}',
        "NL": '{"full_name": "Jan de Vries", "city": "Amsterdam", "state_or_region": "North Holland"}',
        "CA": '{"full_name": "James Smith", "city": "Toronto", "state_or_region": "Ontario"}',
        "AU": '{"full_name": "John Williams", "city": "Sydney", "state_or_region": "New South Wales"}',
        "MX": '{"full_name": "Juan Pérez", "city": "Mexico City", "state_or_region": "Mexico City"}',
        "BR": '{"full_name": "João Silva", "city": "São Paulo", "state_or_region": "São Paulo"}',
        "AR": '{"full_name": "Carlos Fernández", "city": "Buenos Aires", "state_or_region": "Buenos Aires"}',
        "IN": '{"full_name": "Raj Kumar", "city": "Mumbai", "state_or_region": "Maharashtra"}',
        "KR": '{"full_name": "Kim Min-jun", "city": "Seoul", "state_or_region": "Seoul"}',
        "TH": '{"full_name": "Somchai Srisawat", "city": "Bangkok", "state_or_region": "Bangkok"}',
        "ID": '{"full_name": "Budi Santoso", "city": "Jakarta", "state_or_region": "Jakarta"}',
        "PH": '{"full_name": "Juan dela Cruz", "city": "Manila", "state_or_region": "Metro Manila"}',
        "MY": '{"full_name": "Ahmad bin Abdullah", "city": "Kuala Lumpur", "state_or_region": "Kuala Lumpur"}',
        "SG": '{"full_name": "Tan Wei Ming", "city": "Singapore", "state_or_region": "Central Region"}',
        "SA": '{"full_name": "Mohammed Al-Saud", "city": "Riyadh", "state_or_region": "Riyadh Province"}',
        "AE": '{"full_name": "Ahmed Al-Mansoori", "city": "Dubai", "state_or_region": "Dubai"}',
        "EG": '{"full_name": "Mohamed Hassan", "city": "Cairo", "state_or_region": "Cairo Governorate"}',
        "ZA": '{"full_name": "John van der Merwe", "city": "Cape Town", "state_or_region": "Western Cape"}',
        "NG": '{"full_name": "Chukwu Okonkwo", "city": "Lagos", "state_or_region": "Lagos State"}',
        "KE": '{"full_name": "James Kariuki", "city": "Nairobi", "state_or_region": "Nairobi County"}',
        # More examples
        "SY": '{"full_name": "Ahmad Al-Assad", "city": "Damascus", "state_or_region": "Damascus Governorate"}',
        "PS": '{"full_name": "Mohammed Abu Ali", "city": "Gaza", "state_or_region": "Gaza Strip"}',
        "HK": '{"full_name": "Chan Wai Ming", "city": "Hong Kong", "state_or_region": "Central and Western"}',
        "MO": '{"full_name": "Lei Ka Man", "city": "Macau", "state_or_region": "Macau Peninsula"}',
        "TW": '{"full_name": "Chen Wei-ting", "city": "Taipei", "state_or_region": "Taipei City"}',
        "GI": '{"full_name": "John Smith", "city": "Gibraltar", "state_or_region": "Gibraltar"}',
        "PR": '{"full_name": "Carlos Rivera", "city": "San Juan", "state_or_region": "San Juan"}',
        "BT": '{"full_name": "Karma Dorji", "city": "Thimphu", "state_or_region": "Thimphu District"}',
        "LS": '{"full_name": "Thabo Mokoena", "city": "Maseru", "state_or_region": "Maseru District"}',
        "SR": '{"full_name": "Rajesh Ramdin", "city": "Paramaribo", "state_or_region": "Paramaribo District"}',
        "GY": '{"full_name": "David Persaud", "city": "Georgetown", "state_or_region": "Demerara-Mahaica"}',
        "RW": '{"full_name": "Jean Baptiste", "city": "Kigali", "state_or_region": "Kigali City"}',
    }
    
    example = examples.get(iso_code, '{"full_name": "Local Name", "city": "Real City", "state_or_region": "Real Region"}')
    
    # Parse example to extract individual values safely
    import json
    try:
        example_dict = json.loads(example)
        example_name = example_dict.get("full_name", "Local Name")
        example_city = example_dict.get("city", "Real City")
        example_state = example_dict.get("state_or_region", "Real Region")
    except:
        example_name = "Local Name"
        example_city = "Real City"
        example_state = "Real Region"
    
    return f'''Generate JSON for {country_name} (ISO: {iso_code}) with 3 fields:
- "full_name": Realistic person name (first + last, culturally appropriate, NOT place name)
- "city": Real city from {country_name}
- "state_or_region": Real administrative division from {country_name} (NOT country name)

Example: {example}
Rules: Use ONLY real locations from {country_name}, proper encoding, return ONLY JSON.'''

