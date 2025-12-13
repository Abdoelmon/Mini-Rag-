import os
from .BaseController import BaseController
from fastapi import UploadFile
from models.enums import ResponseSignal
from .ProjectController import ProjectController
import re
class DataController(BaseController):
    def __init__(self):
        super().__init__()
        
        self.size_scale = 1048576  # Convert MB to Bytes
    
    def validate_uploaded_file(self, file: UploadFile) -> bool:
        
        if file.content_type not in self.app_settings.FILE_ALLOWED_TYPES:
            return False, ResponseSignal.FILE_TYPE_NOT_SUPPORTED.value
        
        if file.size > self.app_settings.FILE_MAX_SIZE * self.size_scale:
            return False, ResponseSignal.FILE_SIZE_EXCEEDED.value
        
        return True, ResponseSignal.FILE_VALIDATION_SUCCESS.value
    
    def generate_unique_filepath(self, original_filename: str,project_id: str) -> str:
        
        random_key = self.generate_random_string()
        project_path = ProjectController().get_project_path(project_id=project_id)
        cleaned_file_name = self.get_clean_filename(original_filename=original_filename)
        new_file_path = os.path.join(
            project_path,
            random_key + "_" + cleaned_file_name
        )
        while os.path.exists(new_file_path):
            random_key = self.generate_random_string()
            new_file_path = os.path.join(
                project_path,
                random_key + "_" + cleaned_file_name
            )
        return new_file_path, random_key + "_" + cleaned_file_name

    def get_clean_filename(self, original_filename: str) -> str:
        cleaned_file_name = re.sub(r'[^\w.],', '', original_filename.strip())   
        cleaned_file_name = cleaned_file_name.replace(' ', '_')
        return cleaned_file_name