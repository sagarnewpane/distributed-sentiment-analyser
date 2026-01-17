from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from worker.tasks import analyze_url
from worker.celery_app import celery_app
from celery.result import AsyncResult

from motor.motor_asyncio import AsyncIOMotorClient

from fastapi.middleware.cors import CORSMiddleware

# Setup Async Mongo for FastAPI
mongo_client = AsyncIOMotorClient("mongodb://localhost:27017")
db = mongo_client.ai_aggregator

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class AnalysisRequest(BaseModel):
    url: str

@app.post("/analyze")
def trigger_analysis(request: AnalysisRequest):
    # Trigger the background task
    task = analyze_url.delay(request.url)
    return {"task_id": task.id, "status": "Pending"}

@app.get("/result/{task_id}")
def get_result(task_id: str):
    # Connect to the task using its ID
    result = AsyncResult(task_id, app=celery_app)
    
    if result.ready():
        return {
            "task_id": task_id,
            "status": "COMPLETED",
            "data": result.result
        }
    
    return {
        "task_id": task_id,
        "status": result.status,
        "data": None
    }


@app.get("/history")
async def get_history():
    try:
        # Fetch latest 20 items from MongoDB
        cursor = db.analyses.find().sort("timestamp", -1).limit(20)
        results = await cursor.to_list(length=20)
        
        # Format for Frontend (convert ObjectId to string)
        for res in results:
            res["_id"] = str(res["_id"])
        return results
    except Exception as e:
        print(f"DB Error: {e}")
        return []