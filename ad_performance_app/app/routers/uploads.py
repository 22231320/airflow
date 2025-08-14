from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from typing import List
import os
import uuid

APP_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
UPLOAD_DIR = os.path.join(APP_ROOT, "uploads")

router = APIRouter()

ALLOWED_EXTENSIONS = {"csv"}


def _validate_extension(filename: str) -> bool:
	return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@router.post("/csv")
async def upload_csv_files(files: List[UploadFile] = File(...)):
	if not files:
		raise HTTPException(status_code=400, detail="No files uploaded")

	stored_files = []
	os.makedirs(UPLOAD_DIR, exist_ok=True)

	for file in files:
		if not _validate_extension(file.filename):
			raise HTTPException(status_code=400, detail=f"Invalid file type for {file.filename}. Only CSV is allowed.")
		unique_name = f"{uuid.uuid4()}_{file.filename}"
		filepath = os.path.join(UPLOAD_DIR, unique_name)
		# Stream to disk
		with open(filepath, "wb") as out:
			while True:
				chunk = await file.read(1024 * 1024)
				if not chunk:
					break
				out.write(chunk)
		stored_files.append({"original": file.filename, "stored": unique_name, "path": filepath})

	return JSONResponse({"status": "ok", "files": stored_files})