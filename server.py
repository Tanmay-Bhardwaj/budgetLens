import os
import shutil
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from analyzer import BudgetAnalyzer
from parser import parse_pdf
from sectors import SECTOR_MAP

app = FastAPI(title="BudgetLens API")

# Allow CORS since budgetlens.html might be opened directly via file://
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

analyzer = None

@app.on_event("startup")
async def startup_event():
    global analyzer
    print("Starting BudgetAnalyzer model context...")
    analyzer = BudgetAnalyzer()

@app.post("/analyze")
async def analyze_document(file: UploadFile = File(...)):
    # Save uploaded file temporarily to pass to PyPDF2
    temp_path = f"temp_{file.filename}"
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    sentences = parse_pdf(temp_path)
    os.remove(temp_path)
    
    results = []
    
    for sentence in sentences:
        sentence_lower = sentence.lower()
        matched_sectors = []
        
        # Determine matching sectors using SECTOR_MAP keywords
        for sector_key, sector_data in SECTOR_MAP.items():
            if any(kw.lower() in sentence_lower for kw in sector_data["keywords"]):
                matched_sectors.append(sector_key)
                
        # If the sentence doesn't match any sector, skip it.
        if not matched_sectors:
            continue
            
        # Run inference via FinBERT
        analysis = analyzer.analyze_sentence(sentence)
        
        # Append sentence info per sector
        for sector in set(matched_sectors):
            results.append({
                "text": sentence,
                "sector": sector,
                "sentiment": analysis["label"],
                "score": round(analysis["score"], 4)
            })
            
    return results

if __name__ == "__main__":
    import uvicorn
    # uvicorn server:app --reload
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
