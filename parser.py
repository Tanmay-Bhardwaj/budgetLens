import PyPDF2

def extract_text(file):
    """Extracts text from a given PDF file stream."""
    try:
        reader = PyPDF2.PdfReader(file)
        text = ""
        for page in reader.pages:
            t = page.extract_text()
            if t:
                text += t + " "
        return text
    except Exception as e:
        print("Error extracting text:", e)
        return ""

def split_sentences(text):
    """Splits a body of text into an array of sentences."""
    # A simple but robust heuristic: split by period followed by space
    sentences = [s.strip() + "." for s in text.replace("\n", " ").split(". ") if len(s.strip()) > 5]
    return sentences

# Hardcoded demo sentences used when no PDF is provided
DEMO_SENTENCES = [
    "Government raises infrastructure capex by ₹3 lakh crore under PM Gati Shakti.",
    "Defence PLI scheme extended for three more years boosting Make in India.",
    "Import duty on solar panels reduced to support renewable energy adoption.",
    "MUDRA loan limit doubled to ₹20 lakh crore for small business financing.",
    "Coal sector allocation cut significantly as India pivots to clean energy.",
    "The IT sector continues to show strong resilience in digitisation efforts.",
    "Additional taxes levied on imported luxury vehicles to curb outflow.",
    "Subsidies on fertilizers reduced indicating challenges for agrochemicals.",
    "Special relief package announced for the aviation sector to aid recovery.",
    "Significant capital infused into public sector banks to reduce NPA burden."
]
