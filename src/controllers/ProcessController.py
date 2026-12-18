from .baseController import baseController
from .ProjectController import ProjectController
import os
from langchain_community.document_loaders import TextLoader , PyPDFLoader
from models import ProcessingEnums

class ProcessController(baseController):

    def __init__(self,project_id:str):
        super().__init__()

        self.project_id = project_id
        self.project_path = ProjectController().get_project_path(project_id=project_id)

    def get_file_extention(self,file_id:str):
        return os.path.splitext(file_id)[-1]

    def get_file_loader(self,file_id:str):

        file_exten = self.get_file_extention(file_id=file_id)

        file_path = os.path.join(
            self.project_path,
            file_id
        )

        if file_exten == ProcessingEnums.TextEXTENTION.value:
            return TextLoader(file_path,encoding='utf-8')

        if file_exten == ProcessingEnums.PDFEXTENTION.value :
            return PyPDFLoader(file_path)
        
        return None

    def get_file_content(self,file_id:str):
        loader = self.get_file_loader(file_id=file_id)
        return loader.load()