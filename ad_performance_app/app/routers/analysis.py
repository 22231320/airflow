from fastapi import APIRouter, HTTPException, Query
from typing import Dict, Any, List, Optional
import os
from app.services.analysis_service import analyze_files

router = APIRouter()


@router.get("/health")
async def health() -> Dict[str, str]:
	return {"status": "healthy"}


@router.post("/run")
async def run_analysis(file_paths: List[str]) -> Dict[str, Any]:
	# Validate files exist
	for path in file_paths:
		if not os.path.exists(path):
			raise HTTPException(status_code=400, detail=f"File not found: {path}")

	result = analyze_files(file_paths)
	return result