from flask import Flask, render_template, request, jsonify
from datetime import datetime
from analyzer import analyze
from parser import extract_text, split_sentences
from sectors import tag_sector, SECTOR_MAP
from market import get_nifty_snapshot, get_market_news, predict_tomorrow
import os

app = Flask(__name__)

@app.context_processor
def inject_globals():
    return {
        "current_date": datetime.now().strftime("%A, %d %B %Y"),
        "current_year": datetime.now().year
    }

# ── PAGE ROUTES ──

@app.route('/')
def index():
    return render_template('index.html', active='budget')

@app.route('/market')
def market_page():
    snapshot = get_nifty_snapshot()
    news = get_market_news()
    return render_template('market.html',
                           active='market',
                           snapshot=snapshot,
                           news=news)

@app.route('/tomorrow')
def tomorrow_page():
    prediction = predict_tomorrow()
    return render_template('tomorrow.html',
                           active='tomorrow',
                           prediction=prediction)

# ── API ROUTES ──

@app.route('/api/analyze', methods=['POST'])
def analyze_budget():
    demo_mode = request.form.get('demo') == 'true'
    file = request.files.get('pdf')
    
    if demo_mode:
        from parser import DEMO_SENTENCES
        sentences = DEMO_SENTENCES
    else:
        if not file:
            return jsonify({"error": "No file provided"}), 400
        text = extract_text(file)
        sentences = split_sentences(text)
        
    results = []
    for sentence in sentences:
        sector, stocks = tag_sector(sentence)
        if not sector:
            continue
        label, confidence = analyze(sentence)
        results.append({
            "sector": sector,
            "label": label,
            "confidence": confidence,
            "stocks": stocks,
            "line": sentence
        })
    return jsonify({
        "results": results,
        "total": len(results),
        "bullish": sum(1 for r in results if r["label"] == "Bullish"),
        "bearish": sum(1 for r in results if r["label"] == "Bearish"),
        "neutral": sum(1 for r in results if r["label"] == "Neutral")
    })

@app.route('/api/market/snapshot')
def api_snapshot():
    return jsonify(get_nifty_snapshot())

@app.route('/api/market/news')
def api_news():
    return jsonify(get_market_news())

@app.route('/api/market/predict')
def api_predict():
    return jsonify(predict_tomorrow())

@app.route('/api/health')
def health():
    return jsonify({"status": "ok", "model": "BudgetLens-FinBERT",
                    "version": "1.0.0"})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, host='0.0.0.0', port=port)
