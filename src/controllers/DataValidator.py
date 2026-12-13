from  fastapi import UploadFile
from .baseController import baseController
from models import  ResponseSignal
from .ProjectController import ProjectController
import re
import os

class DataValidator(baseController):
    
    def __init__(self):
        super().__init__()
        self.size_scale = 1048576

    def validate_upload_file(self, file : UploadFile):

        if file.content_type not in self.app_sittings.FILE_ALLOWED_TYPES:
            return False , ResponseSignal.FILE_TYPE_NOT_SUPPORTED.value

        if file.size > self.app_sittings.FILE_MAX_SIZE * self.size_scale :
            return False , ResponseSignal.FILE_EXCEEDED_SIZE.value

        return True , ResponseSignal.FILE_VALIDATED_SUCCESS.value

    def generate_unique_filepath(self,orign_file_name:str ,project_id:str):
        
        unique_filename = self.generate_random_string()

        project_path = ProjectController().get_project_path(project_id=project_id) 

        cleaned_file_name = self.get_clean_file_name(orign_file_name=orign_file_name)

        new_file_path = os.path.join(
            project_path,
            unique_filename + "_" + cleaned_file_name
        )

        while os.path.exists(new_file_path):
            self.generate_unique_filename(cleaned_file_name,project_path)
            new_file_path = os.path.join(
                        project_path,
                        unique_filename + "_" + cleaned_file_name
            )
            
        return new_file_path ,unique_filename + "_" + cleaned_file_name

    def get_clean_file_name(self,orign_file_name:str):

        cleaned_file_name = re.sub(r'[^\w.]','',orign_file_name.strip())

        cleaned_file_name = cleaned_file_name.replace(" ","_")

        return cleaned_file_name


