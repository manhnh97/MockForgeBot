"""
Country-specific street names database
Replaces Faker library to ensure accurate, localized street addresses
"""

STREET_NAMES = {
    "US": ["Main St", "Oak Ave", "Park Rd", "Elm St", "First St", "Second Ave", "Maple Dr", "Cedar Ln"],
    "GB": ["High Street", "Church Road", "Park Lane", "Queen Street", "Victoria Road", "King Street", "Mill Lane", "Station Road"],
    "DE": ["Hauptstraße", "Bahnhofstraße", "Kirchstraße", "Dorfstraße", "Gartenstraße", "Bergstraße", "Waldstraße", "Schulstraße"],
    "FR": ["Rue de la République", "Avenue des Champs", "Boulevard Saint-Michel", "Rue du Commerce", "Place de la Mairie", "Rue de la Paix", "Avenue Victor Hugo", "Rue de Paris"],
    "VN": ["Đường Nguyễn Huệ", "Phố Hàng Bông", "Đường Lê Lợi", "Phố Tràng Tiền", "Đường Hoàng Diệu", "Phố Hàng Đào", "Đường Trần Hưng Đạo", "Phố Hàng Gai"],
    "RU": ["улица Ленина", "проспект Мира", "улица Пушкина", "проспект Победы", "улица Советская", "проспект Ленина", "улица Мира", "проспект Гагарина"],
    "JP": ["本町", "中央通り", "駅前通り", "大通り", "商店街", "新道", "旧道", "海岸通り"],
    "CN": ["中山路", "人民路", "解放路", "建设路", "和平路", "胜利路", "光明路", "友谊路"],
    "ES": ["Calle Mayor", "Avenida Principal", "Calle Real", "Plaza Mayor", "Calle San Juan", "Avenida de la Constitución", "Calle del Sol", "Avenida de España"],
    "IT": ["Via Roma", "Corso Umberto", "Via Garibaldi", "Piazza del Duomo", "Via Dante", "Corso Vittorio Emanuele", "Via Mazzini", "Via Cavour"],
    "AF": ["Jada-e-Maiwand", "Chicken Street", "Flower Street", "Bazaar Street", "Kabul Street", "Main Road", "City Road", "Central Street"],
    "AL": ["Rruga Durrësi", "Bulevardi Dëshmorët e Kombit", "Rruga Myslym Shyri", "Rruga Kavajës", "Rruga Elbasanit", "Rruga Tiranës", "Bulevardi Zogu I", "Rruga e Barrikadave"],
    "AM": ["Abovyan Street", "Mashtots Avenue", "Tumanyan Street", "Sayat-Nova Avenue", "Northern Avenue", "Republic Square", "Komitas Avenue", "Baghramyan Avenue"],
    "AS": ["Main Street", "Fagatogo Road", "Pago Pago Road", "Utulei Road", "Tafuna Road", "Vaitogi Road", "Leone Road", "Fagaalu Road"],
    "AD": ["Avinguda Meritxell", "Carrer de la Unió", "Avinguda Carlemany", "Carrer Major", "Avinguda del Príncep Benlloch", "Carrer de les Escoles", "Avinguda de les Escoles", "Carrer de la Plaça"],
    "AO": ["Avenida 4 de Fevereiro", "Rua Major Kanhangulo", "Avenida Lenine", "Rua Amílcar Cabral", "Avenida Murtala Mohammed", "Rua da Missão", "Avenida Comandante Valódia", "Rua da Marginal"],
    "AW": ["Caya G. F. Betico Croes", "Wilhelminastraat", "J. E. Irausquin Boulevard", "Sasakiweg", "L. G. Smith Boulevard", "Caya Ernest", "Caya Guillermo", "Caya Frans Figaroa"],
    "AG": ["High Street", "Nevis Street", "Market Street", "Church Street", "Long Street", "Newgate Street", "Redcliffe Street", "Temple Street"],
    "AI": ["The Valley", "Sandy Ground", "The Quarter", "Island Harbour", "Blowing Point", "South Hill", "North Hill", "West End"],
    "AQ": ["McMurdo Station", "Amundsen-Scott Station", "Palmer Station", "Rothera Station", "Casey Station", "Davis Station", "Mawson Station", "Vostok Station"],
    "BB": ["Broad Street", "Bay Street", "High Street", "Queen Street", "Church Street", "Main Road", "Spring Garden", "Worthing Road"],
    "KY": ["West Bay Road", "Seven Mile Beach", "Harbour Drive", "Fort Street", "Cardinal Avenue", "South Church Street", "Walkers Road", "Crewe Road"],
    "CO": ["Carrera 7", "Avenida 19", "Calle 72", "Carrera 15", "Avenida El Dorado", "Calle 100", "Carrera 30", "Avenida Boyacá"],
    "PM": ["Rue de la République", "Rue du Général de Gaulle", "Rue de l'Église", "Avenue du Général Leclerc", "Rue de la Mairie", "Place du Général de Gaulle", "Rue de la Poste", "Avenue Bénédicte"],
    "TR": ["Atatürk Caddesi", "İstiklal Caddesi", "Cumhuriyet Caddesi", "Mehmet Akif Ersoy Caddesi", "Kemal Atatürk Bulvarı", "Taksim Caddesi", "Bağdat Caddesi", "Halaskargazi Caddesi"],
    "UY": ["Avenida 18 de Julio", "Calle Sarandí", "Rambla República Argentina", "Avenida Agraciada", "Calle Colonia", "Bulevar Artigas", "Avenida Libertador", "Calle Ejido"],
    "PL": ["ul. Krakowska", "ul. Warszawska", "ul. Główna", "ul. Słowackiego", "ul. Mickiewicza", "ul. Piłsudskiego", "ul. Kościuszki", "ul. Długa"],
    "MA": ["Rue Mohammed V", "Avenue Hassan II", "Boulevard Mohammed VI", "Rue de la Liberté", "Avenue des FAR", "Rue Allal Ben Abdellah", "Boulevard Zerktouni", "Avenue Mohammed V"],
    "MZ": ["Avenida Julius Nyerere", "Rua da Resistência", "Avenida 25 de Setembro", "Rua de Bagamoyo", "Avenida Eduardo Mondlane", "Rua da Marginal", "Avenida Samora Machel", "Rua Consiglieri Pedroso"],
    "NL": ["Hoofdstraat", "Kerkstraat", "Stationsweg", "Dorpsstraat", "Marktstraat", "Schoolstraat", "Parklaan", "Molenstraat"],
    "BE": ["Rue de la Station", "Avenue de la Liberté", "Rue du Commerce", "Boulevard de la République", "Rue de l'Église", "Avenue des Arts", "Rue Neuve", "Chaussée de Waterloo"],
    "CH": ["Bahnhofstrasse", "Hauptstrasse", "Kirchgasse", "Dorfstrasse", "Marktplatz", "Schulstrasse", "Bergstrasse", "Seestrasse"],
    "AT": ["Hauptstraße", "Bahnhofstraße", "Kirchgasse", "Dorfstraße", "Marktplatz", "Schulstraße", "Bergstraße", "Ringstraße"],
    "SE": ["Storgatan", "Kungsgatan", "Vasagatan", "Drottninggatan", "Birger Jarlsgatan", "Strandvägen", "Östermalm", "Sveavägen"],
    "NO": ["Storgata", "Kongens gate", "Karl Johans gate", "Akersgata", "Frognerveien", "Bogstadveien", "Majorstuen", "Bygdøy allé"],
    "DK": ["Hovedgaden", "Kongensgade", "Strøget", "Nørregade", "Vesterbrogade", "Østergade", "Amagertorv", "Nyhavn"],
    "FI": ["Mannerheimintie", "Esplanadi", "Keskuskatu", "Aleksanterinkatu", "Unioninkatu", "Hämeenkatu", "Kauppakatu", "Puistokatu"],
    "PT": ["Rua da Liberdade", "Avenida da República", "Rua do Comércio", "Avenida dos Aliados", "Rua Augusta", "Avenida da Boavista", "Rua de Santa Catarina", "Praça do Comércio"],
    "GR": ["Λεωφόρος Συγγρού", "Οδός Πατησίων", "Λεωφόρος Κηφισίας", "Οδός Ερμού", "Λεωφόρος Βασιλίσσης Σοφίας", "Οδός Ακαδημίας", "Πλατεία Συντάγματος", "Οδός Πανεπιστημίου"],
    "CZ": ["Václavské náměstí", "Národní třída", "Pařížská", "Karlova", "Celetná", "Na Příkopě", "Vodičkova", "Jungmannova"],
    "HU": ["Andrássy út", "Váci utca", "Kossuth Lajos utca", "Rákóczi út", "Bajcsy-Zsilinszky út", "Király utca", "Dohány utca", "Rákóczi tér"],
    "RO": ["Calea Victoriei", "Strada Lipscani", "Bulevardul Unirii", "Strada Nicolae Bălcescu", "Calea Moșilor", "Strada Franceză", "Bulevardul Magheru", "Strada Amzei"],
    "BG": ["булевард Витоша", "улица Графа Игнатиева", "булевард Цариградско шосе", "улица Раковски", "булевард България", "улица Славянска", "площад Славейков", "улица Цар Освободител"],
    "HR": ["Ilica", "Tkalčićeva", "Jelačićev trg", "Radićeva", "Masarykova", "Vlaška", "Petrinjska", "Gajeva"],
    "SK": ["Hlavná ulica", "Námestie SNP", "Obchodná ulica", "Hviezdoslavovo námestie", "Michalská ulica", "Ventúrska ulica", "Zelená ulica", "Laurinská ulica"],
    "SI": ["Prešernova cesta", "Miklošičeva cesta", "Trubarjeva cesta", "Čopova ulica", "Wolfova ulica", "Gosposvetska cesta", "Trg republike", "Kongresni trg"],
    "KR": ["강남대로", "을지로", "명동길", "종로", "신촌로", "홍대입구역", "이태원로", "압구정로"],
    "TH": ["ถนนสุขุมวิท", "ถนนสีลม", "ถนนพหลโยธิน", "ถนนรัชดาภิเษก", "ถนนเพชรบุรี", "ถนนราชดำริ", "ถนนอโศก", "ถนนสาทร"],
    "ID": ["Jalan Sudirman", "Jalan Thamrin", "Jalan Gatot Subroto", "Jalan Rasuna Said", "Jalan Hayam Wuruk", "Jalan Gajah Mada", "Jalan Diponegoro", "Jalan Ahmad Yani"],
    "PH": ["EDSA", "Roxas Boulevard", "Ayala Avenue", "Ortigas Avenue", "Quezon Avenue", "Taft Avenue", "Rizal Avenue", "Commonwealth Avenue"],
    "MY": ["Jalan Bukit Bintang", "Jalan Ampang", "Jalan Tun Razak", "Jalan Sultan Ismail", "Jalan Pudu", "Jalan Petaling", "Jalan Masjid India", "Jalan Tuanku Abdul Rahman"],
    "SG": ["Orchard Road", "Marina Bay", "Raffles Place", "Clarke Quay", "Bugis Street", "Chinatown", "Little India", "HarbourFront"],
    "IN": ["MG Road", "Connaught Place", "Park Street", "Marine Drive", "Brigade Road", "Commercial Street", "Church Street", "Linking Road"],
    "BD": ["Gulshan Avenue", "Dhanmondi Road", "Banani Road", "Motijheel", "New Market", "Farmgate", "Mirpur Road", "Tejgaon"],
    "PK": ["Main Boulevard", "Shahrah-e-Faisal", "Mall Road", "The Mall", "Jinnah Avenue", "F-7 Markaz", "G-11 Markaz", "DHA Phase 5"],
    "LK": ["Galle Road", "Marine Drive", "Duplication Road", "Baseline Road", "Kandy Road", "Negombo Road", "Colombo Road", "Gampaha Road"],
    "SA": ["شارع الملك فهد", "طريق الملك عبدالعزيز", "شارع التحلية", "طريق الخليج", "شارع العليا", "طريق الأمير سلطان", "شارع الجامعة", "طريق الدائري"],
    "AE": ["Sheikh Zayed Road", "Jumeirah Beach Road", "Al Wasl Road", "Al Khaleej Road", "Corniche Road", "Al Maktoum Street", "Al Rigga Road", "Al Mina Road"],
    "IL": ["רחוב דיזנגוף", "שדרות רוטשילד", "רחוב אלנבי", "שדרות בן גוריון", "רחוב הרצל", "שדרות נורדאו", "רחוב גורדון", "שדרות שאול המלך"],
    "IQ": ["شارع الرشيد", "شارع الكرادة", "شارع السعدون", "شارع المتنبي", "شارع الجمهورية", "شارع الكاظمية", "شارع الباب الشرقي", "شارع الرافدين"],
    "IR": ["خیابان ولیعصر", "خیابان انقلاب", "خیابان جمهوری", "خیابان آزادی", "خیابان کریمخان", "خیابان فردوسی", "خیابان استاد معین", "خیابان پاسداران"],
    "ZA": ["Main Road", "Church Street", "Long Street", "Bree Street", "Adderley Street", "Strand Street", "Loop Street", "Wale Street"],
    "EG": ["شارع التحرير", "شارع رمسيس", "شارع الهرم", "شارع النيل", "شارع كورنيش", "شارع المعز", "شارع الأزهر", "شارع القاهرة"],
    "NG": ["Adeniji Jones", "Awolowo Road", "Ikeja Road", "Lagos Road", "Marina", "Broad Street", "Victoria Island", "Lekki"],
    "KE": ["Moi Avenue", "Kenyatta Avenue", "Tom Mboya Street", "Ngong Road", "Waiyaki Way", "Thika Road", "Jogoo Road", "Mombasa Road"],
    "TZ": ["Samora Avenue", "Independence Avenue", "Nyerere Road", "Ali Hassan Mwinyi Road", "Bagamoyo Road", "Morogoro Road", "Old Bagamoyo Road", "Msasani Road"],
    "ET": ["Churchill Avenue", "Bole Road", "Ras Abebe Aregay Street", "Mexico Square", "Piazza", "Arat Kilo", "Megenagna", "Bole"],
    "GH": ["Oxford Street", "Ring Road", "Independence Avenue", "Liberation Road", "Cantonments Road", "Airport Road", "Spintex Road", "Tema Motorway"],
    "MX": ["Avenida Reforma", "Paseo de la Reforma", "Avenida Insurgentes", "Calle Madero", "Avenida Juárez", "Calle 5 de Mayo", "Avenida Revolución", "Calle Hidalgo"],
    "BR": ["Avenida Paulista", "Rua Augusta", "Avenida Atlântica", "Rua do Ouvidor", "Avenida Copacabana", "Rua das Flores", "Avenida Beira Mar", "Rua da Praia"],
    "AR": ["Avenida 9 de Julio", "Avenida Corrientes", "Avenida Santa Fe", "Calle Florida", "Avenida Córdoba", "Avenida Rivadavia", "Avenida del Libertador", "Calle San Martín"],
    "CL": ["Avenida Providencia", "Avenida Las Condes", "Avenida Libertador", "Calle Estado", "Avenida O'Higgins", "Calle Moneda", "Avenida España", "Calle Huérfanos"],
    "PE": ["Avenida Javier Prado", "Avenida Arequipa", "Jirón de la Unión", "Avenida Larco", "Avenida Brasil", "Jirón Lampa", "Avenida Garcilaso", "Jirón Ucayali"],
    "VE": ["Avenida Bolívar", "Avenida Francisco de Miranda", "Avenida Libertador", "Calle Real de Sabana Grande", "Avenida Casanova", "Calle El Recreo", "Avenida Los Palos Grandes", "Calle La Candelaria"],
    "EC": ["Avenida Amazonas", "Avenida 6 de Diciembre", "Avenida Naciones Unidas", "Calle Guayaquil", "Avenida Colón", "Calle Rocafuerte", "Avenida 10 de Agosto", "Calle Benalcázar"],
    "BO": ["Avenida 16 de Julio", "Calle Sagárnaga", "Avenida Mariscal Santa Cruz", "Calle Potosí", "Avenida Camacho", "Calle Linares", "Avenida Arce", "Calle Illampu"],
    "PY": ["Avenida Mariscal López", "Avenida España", "Calle Palma", "Avenida República", "Calle Estrella", "Avenida Artigas", "Calle Colón", "Avenida Fernando de la Mora"],
    "CA": ["Main Street", "Queen Street", "Yonge Street", "Ste-Catherine Street", "Robson Street", "Granville Street", "Bloor Street", "Bay Street"],
    "AU": ["George Street", "Collins Street", "Bourke Street", "Swanston Street", "Queen Street", "King Street", "Elizabeth Street", "Flinders Street"],
    "NZ": ["Queen Street", "Lambton Quay", "Cuba Street", "Courtenay Place", "High Street", "Papanui Road", "Riccarton Road", "Cashel Street"],
    "SY": ["شارع الجمهورية", "شارع النصر", "شارع الحمراء", "شارع بغداد", "شارع المتنبي", "شارع القوتلي", "شارع العروبة", "شارع الثورة"],
    "PS": ["شارع يافا", "شارع صلاح الدين", "شارع القدس", "شارع نابلس", "شارع رام الله", "شارع الخليل", "شارع بيت لحم", "شارع غزة"],
    "HK": ["Queen's Road", "Nathan Road", "Des Voeux Road", "Canton Road", "Hennessy Road", "Lockhart Road", "Gloucester Road", "Connaught Road"],
    "MO": ["Avenida de Almeida Ribeiro", "Rua do Campo", "Avenida da Praia Grande", "Rua da Praia do Manduco", "Avenida do Infante D. Henrique", "Rua de São Paulo", "Avenida de Horta e Costa", "Rua da Felicidade"],
    "TW": ["中山路", "中正路", "民生路", "民族路", "民權路", "建國路", "成功路", "自由路"],
    "GI": ["Main Street", "Irish Town", "Waterport", "Line Wall Road", "Europa Road", "Queensway", "Dudley Ward Way", "Rosia Road"],
    "PR": ["Calle Fortaleza", "Avenida Ponce de León", "Calle del Cristo", "Avenida Ashford", "Calle Loíza", "Avenida Muñoz Rivera", "Calle San Francisco", "Avenida Fernández Juncos"],
    "BT": ["Norzin Lam", "Chang Lam", "Wogzin Lam", "Thori Lam", "Chubachu", "Motithang", "Babesa", "Dechencholing"],
    "LS": ["Kingsway", "Main Road", "Pioneer Road", "Constitution Road", "Maseru Road", "Moshoeshoe Road", "Pitso Ground", "Maseru Mall"],
    "SR": ["Waterkant", "Domineestraat", "Keizerstraat", "Maagdenstraat", "Jodenbreestraat", "Heerenstraat", "Wagenwegstraat", "Gravenstraat"],
    "GY": ["Main Street", "Water Street", "Church Street", "High Street", "Regent Street", "Camp Street", "Brickdam", "Avenue of the Republic"],
    "RW": ["KG 7 Avenue", "KN 3 Avenue", "KG 17 Avenue", "KG 9 Avenue", "KN 4 Avenue", "KG 2 Avenue", "KG 1 Avenue", "KG 5 Avenue"],
    "DZ": ["Rue Didouche Mourad", "Boulevard Che Guevara", "Rue Larbi Ben M'hidi", "Avenue de l'ANL", "Rue de la Liberté", "Boulevard Zirout Youcef", "Rue Ahmed Zabana", "Avenue Pasteur"],
    "CI": ["Boulevard de la République", "Avenue Franchet d'Esperey", "Rue du Commerce", "Boulevard de Gaulle", "Avenue Nangui Abrogoua", "Rue des Jardins", "Boulevard de la Paix", "Avenue Jean-Paul II"],
    "UA": ["вулиця Хрещатик", "проспект Перемоги", "вулиця Банкова", "проспект Науки", "вулиця Незалежності", "проспект Шевченка", "вулиця Саксаганського", "проспект Миру"],
    "GE": ["Rustaveli Avenue", "Agmashenebeli Avenue", "Chavchavadze Avenue", "Akhmeteli Street", "Tabukashvili Street", "Leselidze Street", "Abashidze Street", "Melikishvili Street"],
}


def get_street_names(iso_code: str) -> list[str]:
    """
    Get list of street names for a country.
    
    Args:
        iso_code: ISO 3166-1 alpha-2 country code
    
    Returns:
        List of street name strings
    
    Note:
        Falls back to generic English street names if country not supported
    """
    return STREET_NAMES.get(iso_code.upper(), ["Main Street", "Oak Avenue", "Park Road", "Elm Street"])

