import os
import tempfile

from fastapi import APIRouter, UploadFile, File, HTTPException

from ai.detection import analyze_video

router = APIRouter(prefix="/video", tags=["AI Video Analysis"])

ALLOWED_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv"}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB


@router.post("/analyze")
async def analyze_uploaded_video(file: UploadFile = File(...)):
    extension = os.path.splitext(file.filename or "")[1].lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported video format."
        )

    content = await file.read()

    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Video size must not exceed 50 MB."
        )

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=extension
        ) as temp_file:
            temp_file.write(content)
            temp_path = temp_file.name

        result = analyze_video(temp_path)

        return {
            "message": "Video analysis completed",
            "analysis": result
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Video analysis failed: {str(error)}"
        )

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)