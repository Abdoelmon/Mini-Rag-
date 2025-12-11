from fastapi import APIRouter, FastAPI, Depends, UploadFile, status
from fastapi.responses import JSONResponse
import os
from helpers.config import get_settings, Settings
from controllers import DataController, ProjectController
import aiofile

data_router = APIRouter( 
    prefix="/api/v1/data",
    tags=["api_v1", "data"],
    )
@data_router.post("/upload/{project_id}")
async def upload_data(project_id: str, file: UploadFile,
                      app_settings: Settings = Depends(get_settings)):
    is_valid, message = DataController().validate_uploaded_file(file=file)
    
    if not is_valid:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": message}
        )
    project_path = ProjectController().get_project_path(project_id=project_id)
    file_path = os.path.join(
        project_path,
        file.filename
        )
    