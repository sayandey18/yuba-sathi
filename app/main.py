from fastapi import FastAPI
from app.core.config import settings
from app.api import auth, forms, files
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Banglar Yuva Sathi API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(forms.router)
app.include_router(files.router)
# app.include_router(dashboard.router)

@app.get("/")
def root():
    return {"app": "Banglar Yuva Sathi", "env": settings.ENV}