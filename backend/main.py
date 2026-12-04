import os
import pandas as pd
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from analyzer import analyze_dataframe, parse_uploaded_file

app = FastAPI(
    title="Data Detective API",
    description="API d'audit de qualite, coherence et tracabilite des donnees - Nuit de l'Info 2026",
    version="1.0.0",
)

# Autoriser le Frontend React (local et Vercel) a appeler l'API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAMPLE_DIR = os.path.join(BASE_DIR, "sample_data")

DEMO_FILES = {
    "ecommerce": "ecommerce_dirty.csv",
    "rh": "rh_medium.csv",
    "finance": "finance_clean.csv",
}


@app.get("/")
def health_check():
    return {
        "status": "online",
        "service": "Data Detective API",
        "available_demos": list(DEMO_FILES.keys()),
    }


@app.post("/analyze")
async def analyze_file(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Nom de fichier manquant.")

    try:
        content = await file.read()
        df = parse_uploaded_file(content, file.filename)
        report = analyze_dataframe(df, file.filename)
        return report
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de l'analyse : {str(e)}")


@app.get("/demo/{dataset_name}")
def analyze_demo(dataset_name: str):
    if dataset_name not in DEMO_FILES:
        raise HTTPException(
            status_code=404,
            detail=f"Demo introuvable. Choix disponibles : {list(DEMO_FILES.keys())}",
        )

    filename = DEMO_FILES[dataset_name]
    filepath = os.path.join(SAMPLE_DIR, filename)

    if not os.path.exists(filepath):
        raise HTTPException(status_code=500, detail="Fichier exemple manquant sur le serveur.")

    df = pd.read_csv(filepath)
    return analyze_dataframe(df, filename)