
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from slowapi.errors import RateLimitExceeded

from app.core.config import settings
from app.core.rate_limiter import limiter

from app.api.auth import router as auth_router
from app.api.job import router as job_router
from app.api.resume import router as resume_router
from app.api.profile import router as profile_router
from app.api.reward import router as reward_router
from app.api.discover import router as discover_router
from app.api.telegram import router as telegram_router
from app.api.telegram_webhook import router as telegram_webhook_router


app = FastAPI(
    title="AI Job Search Assistant",
    description="An intelligent platform to help users find jobs and manage applications.",
    version="1.0.0",
    swagger_ui_parameters={"persistAuthorization": True}
)


# Configure Rate Limiter
app.state.limiter = limiter


# Custom Rate Limit Error Handler
@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(
    request: Request,
    exc: RateLimitExceeded
):
    return JSONResponse(
        status_code=429,
        content={
            "detail": (
                "Too many requests. "
                "Please try again later."
            )
        }
    )


# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API Routers
app.include_router(auth_router)
app.include_router(job_router)
app.include_router(resume_router)
app.include_router(profile_router)
app.include_router(reward_router)
app.include_router(discover_router)
app.include_router(telegram_router)
app.include_router(telegram_webhook_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to AI Job Search Assistant!",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
