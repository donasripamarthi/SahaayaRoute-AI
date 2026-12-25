from fastapi import FastAPI
from backend.accident import router as accident_router
from backend.database import initialize_database
from backend.hospitals import router as hospital_router
from backend.video_analysis import router as video_router
app = FastAPI(
    title="SahaayaRoute AI",
    description="Emergency Response Coordination Platform",
    version="1.0.0"
)

@app.on_event("startup")
def startup():
    initialize_database()

app.include_router(accident_router, prefix="/api")
app.include_router(hospital_router, prefix="/api")
app.include_router(video_router, prefix="/api")

@app.get("/")
def home():
    return {
        "message": "Welcome to SahaayaRoute AI",
        "status": "running"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}
