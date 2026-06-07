import os
from fastapi import APIRouter, HTTPException

from app.models.schemas import ProjectAnalysisRequest, ProjectAnalysisResponse
from app.services.project_service import project_service
from app.config import settings

router = APIRouter(prefix="/project", tags=["project"])


def _validate_path(file_path: str) -> str:
    resolved = os.path.realpath(file_path)
    allowed_dirs = [os.path.realpath(d.strip()) for d in settings.ALLOWED_PROJECT_DIRS.split(",")]
    if not any(resolved.startswith(d) for d in allowed_dirs):
        raise HTTPException(status_code=403, detail="访问的路径不在允许的目录范围内")
    return resolved


@router.post("/analyze", response_model=ProjectAnalysisResponse)
async def analyze_project(request: ProjectAnalysisRequest):
    safe_path = _validate_path(request.project_path)
    result = await project_service.analyze_project(safe_path)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result


@router.post("/analyze-scene")
async def analyze_scene(file_path: str):
    safe_path = _validate_path(file_path)
    result = await project_service.analyze_scene_file(safe_path)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result


@router.post("/analyze-script")
async def analyze_script(file_path: str):
    safe_path = _validate_path(file_path)
    result = await project_service.analyze_gdscript(safe_path)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result
