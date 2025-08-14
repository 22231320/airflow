from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.routers import uploads, analysis
import os

app = FastAPI(title="Ad Performance Analysis API", version="0.1.0")

app.add_middleware(
	CORSMiddleware,
	allow_origins=["*"],
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)

app.include_router(uploads.router, prefix="/api/uploads", tags=["uploads"]) 
app.include_router(analysis.router, prefix="/api/analysis", tags=["analysis"]) 

static_dir = os.path.join(os.path.dirname(__file__), "static")
app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")