from fastapi import APIRouter, Depends, UploadFile, status
from fastapi.responses import JSONResponse
from helpers.config import get_settings, Settings
from controllers import DataController, ProjectController
import aiofile
from models.enums import ResponseSignal
import logging

logger = logging.getLogger("uvicorn.error")

data_router = APIRouter( 
    prefix="/api/v1/data",
    tags=["api_v1", "data"],
    )
@data_router.post("/upload/{project_id}")
async def upload_data(project_id: str, file: UploadFile,
                      app_settings: Settings = Depends(get_settings)):
    Data_Controller = DataController()
    is_valid, message = Data_Controller.validate_uploaded_file(file=file)

    if not is_valid:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": message}
        )
    project_dir_path = ProjectController().get_project_path(project_id=project_id)
    file_path, file_id = Data_Controller.generate_unique_filepath(
        original_filename=file.filename,
        project_id=project_id
    )
    try:
        async with aiofile.async_open(file_path, 'wb') as f:
            while chunk := await file.read(app_settings.FILE_DEFAULT_CHUNK_SIZE):
                await f.write(chunk)
    except Exception as e:
        
        logger.error(f"File upload failed: {e}")
        
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": ResponseSignal.FILE_UPLOAD_FAILURE.value}
        )
           
    return JSONResponse(
            content={"detail": ResponseSignal.FILE_UPLOAD_SUCCESS.value,
                     "file_id": file_id
                }
        )