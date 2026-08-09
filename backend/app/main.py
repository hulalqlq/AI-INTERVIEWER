from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.interview import router as interview_router

from app.services.vector_store import ensure_index_built

# Build the curriculum index on startup (optional)
# This will run once when the app starts
ensure_index_built()
app = FastAPI(
    title="AI Technical Interviewer",
    description="Adaptive AI Technical Interview Agent",
    version="1.0.0"
)


# ==========================================
# CORS CONFIGURATION
# ==========================================

app.add_middleware(
    CORSMiddleware,

    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],
)


# ==========================================
# INTERVIEW API
# ==========================================

app.include_router(interview_router)


# ==========================================
# ROOT
# ==========================================

@app.get("/")
def root():
    return {
        "message": "AI Technical Interviewer API is running"
    }


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get("/health")
def health():
    return {
        "status": "healthy"
    }