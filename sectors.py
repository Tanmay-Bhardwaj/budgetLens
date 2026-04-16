# Sectors tracked (10 sectors)
SECTOR_MAP = {
    "Infrastructure": ["capex", "gati shakti", "highway", "infrastructure", "construction", "cement"],
    "Defence": ["defence", "make in india", "military", "hal", "bel", "aerospace"],
    "Renewable Energy": ["solar", "wind", "renewable", "clean energy", "green"],
    "Banking & Finance": ["banks", "npa", "rbi", "sebi", "capital", "repo", "psu bank", "jan dhan"],
    "Agriculture": ["agriculture", "farmer", "msp", "pm kisan", "fertilizer", "agrochemical"],
    "IT & Tech": ["it sector", "tech", "digitisation", "software", "ai", "cloud"],
    "Healthcare": ["health", "ayushman bharat", "pharma", "hospitals", "medical"],
    "Automotive": ["auto", "vehicles", "ev", "electric vehicles", "pli"],
    "Railways": ["railway", "vande bharat", "irfc", "rvnl", "trains"],
    "FMCG": ["consumer goods", "retail", "rural consumption", "fmcg", "inflation"]
}

STOCKS_MAP = {
    "Infrastructure": "L&T, ACC, Ambuja",
    "Defence": "HAL, BEL, Mazagon Dock",
    "Renewable Energy": "Adani Green, Tata Power",
    "Banking & Finance": "SBI, HDFC Bank, ICICI Bank",
    "Agriculture": "UPL, PI Industries, Coromandel",
    "IT & Tech": "TCS, Infosys, Wipro",
    "Healthcare": "Sun Pharma, Dr. Reddy's",
    "Automotive": "Tata Motors, M&M, Maruti",
    "Railways": "IRFC, RVNL, Titagarh",
    "FMCG": "ITC, HUL, Nestle"
}

def tag_sector(sentence):
    """
    Returns (Sector Name, Related Stocks) if a sector keyword is found in the sentence.
    Otherwise returns (None, None).
    """
    s_lower = sentence.lower()
    for sector, keywords in SECTOR_MAP.items():
        if any(kw in s_lower for kw in keywords):
            return sector, STOCKS_MAP.get(sector, "")
    return None, None
