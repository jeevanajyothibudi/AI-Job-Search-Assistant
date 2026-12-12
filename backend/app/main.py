from fastapi import FastAPI
from app.api.auth import router as auth_router

app = FastAPI(
    title="AI Job Search Assistant",
    description="An intelligent platform to help users find jobs and manage applications.",
    version="1.0.0"
)

app.include_router(auth_router)

@app.get("/")
def home():
    return {
        "message": "Welcome to AI Job Search Assistant!",
        "status": "running"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}