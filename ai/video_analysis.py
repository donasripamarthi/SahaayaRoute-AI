
import tempfile
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException

from ai.detection import analyze_video

router = APIRouter(
    prefix="/video",
    tags=["AI Video Analysis"]
)

ALLOWED_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv"}
MAX_SIZE = 50 * 1024 * 1024


@router.post("/analyze")
async def analyze_uploaded_video(file: UploadFile = File(...)):

    extension = Path(file.filename or "").suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported video format."
        )

    content = await file.read(MAX_SIZE + 1)

    if len(content) > MAX_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Video exceeds the 50 MB limit."
        )

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded video is empty."
        )

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=extension,
            delete=False
        ) as temp_file:

            temp_file.write(content)
            temp_path = Path(temp_file.name)

        result = analyze_video(temp_path)

        return {
            "message": "Video analysis completed.",
            "analysis": result
        }

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Video analysis failed: {str(error)}"
        )

    finally:
        if temp_path and temp_path.exists():
            temp_path.unlink()
