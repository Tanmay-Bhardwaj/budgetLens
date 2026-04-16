import random

def analyze(sentence):
    """
    Analyzes a given sentence and returns (label, confidence).
    Labels: 'Bullish', 'Bearish', 'Neutral'.
    Currently simulates model response via keyword matching,
    but prepared for actual FinBERT inference.
    """
    text_lower = sentence.lower()
    
    bullish_keywords = ["boost", "growth", "increase", "allocate", "positive", "raise", "subsidies", "support", "double", "invest"]
    bearish_keywords = ["cut", "reduce", "tax", "penalty", "decrease", "negative", "withdraw", "restrict", "challenge", "decline"]
    
    bullish_score = sum(1 for word in bullish_keywords if word in text_lower)
    bearish_score = sum(1 for word in bearish_keywords if word in text_lower)
    
    confidence = round(random.uniform(0.70, 0.99), 2)
    
    if bullish_score > bearish_score:
        return "Bullish", confidence
    elif bearish_score > bullish_score:
        return "Bearish", confidence
    else:
        return "Neutral", confidence
