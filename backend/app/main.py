from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.job import router as job_router
from app.api.resume import router as resume_router
from app.api.reward import router as reward_router


app = FastAPI(
    title="AI Job Search Assistant",
    description="An intelligent platform to help users find jobs and manage applications.",
    version="1.0.0",
    swagger_ui_parameters={"persistAuthorization": True}
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth_router)
app.include_router(job_router)
app.include_router(resume_router)
app.include_router(reward_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to AI Job Search Assistant!",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}