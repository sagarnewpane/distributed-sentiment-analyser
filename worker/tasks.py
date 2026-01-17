import trafilatura
import httpx
from transformers import pipeline
from worker.celery_app import celery_app
from pymongo import MongoClient
import time

#  Setup Mongo Connection
client = MongoClient("mongodb://localhost:27017")
db = client.ai_aggregator
collection = db.analyses

CUSTOM_HEADERS = {"User-Agent": "Mozilla/5.0 ..."}
sentiment_analyzer = pipeline("sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english")

@celery_app.task(name="worker.tasks.analyze_url")
def analyze_url(url: str):
    # --- Fetching Logic ---
    try:
        with httpx.Client(headers=CUSTOM_HEADERS, follow_redirects=True) as h_client:
            response = h_client.get(url)
            html_content = response.text
    except Exception as e:
        return {"error": f"Fetch failed: {str(e)}"}

    text = trafilatura.extract(html_content)
    if not text: return {"error": "Extraction failed"}

    # --- AI Logic ---
    result = sentiment_analyzer(text[:512])[0]
    
    # --- Database Logic ---
    document = {
        "url": url,
        "sentiment": result['label'],
        "confidence": round(result['score'], 4),
        "text_snippet": text[:50],
        "timestamp": time.time()
    }
    
    # Save to MongoDB
    collection.insert_one(document)
    
    # Return it so Celery result backend also has it
    document.pop("_id") # Remove Mongo ID for JSON serialization
    return document