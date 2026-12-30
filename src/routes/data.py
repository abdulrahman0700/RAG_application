from  fastapi import FastAPI , APIRouter , Depends , UploadFile , status , Request
from fastapi.responses import JSONResponse
from helper.config import get_sittings , Sittings
from controllers import DataValidator, ProjectController , ProcessController
import aiofiles
import os
from models import  ResponseSignal
import logging
from .schemes.data import ProcessRequest
from models.ProjectModel import ProjectModel ,db_schema
from models.ChunkModel import ChunkModel
from models.db_schemas import DataChunk

logger = logging.getLogger("uvicorn.error")

data_router = APIRouter(
    prefix="/api/v1/data",
    tags=['api_v1' ,'data']
)


@data_router.post("/upload/{project_id}")
async def upload_data(request : Request, project_id:str , file : UploadFile , 
                    app_sittings : Sittings = Depends(get_sittings)):


    Project_model = ProjectModel(
        db_client=request.app.db_client
    )

    project = await Project_model.get_project_or_create_project(
        project_id=project_id
    )

    data_validator = DataValidator()

    is_valid , file_uploaded_state = data_validator.validate_upload_file(file=file)

    if not is_valid :
        return JSONResponse(
            status.HTTP_400_BAD_REQUEST,
            content={
                "signal": file_uploaded_state
            }
        )
    
    project_path_dir = ProjectController().get_project_path(project_id=project_id)
    file_path , unique_key = data_validator.generate_unique_filepath(
        orign_file_name=file.filename,
        project_id=project_id
    )
    
    try:
        async with aiofiles.open(file_path,'wb') as f :
            while chunks := await file.read(app_sittings.FILE_DEFAULT_CHUNK_SIZE):
                await f.write(chunks)
    except Exception as e :
        # print(e)
        logger.error(f"Error while uploading the file {e}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "signal":ResponseSignal.FILE_UPLOADED_FAILDED.value
            }
        )

    return JSONResponse(
                content={
                    "signal": ResponseSignal.FILE_UPLOADED_SUCCESS.value,
                    "Unique_id" : unique_key
                }
            )

@data_router.post("/process/{project_id}")
async def processing(request : Request , project_id : str , process_request : ProcessRequest):

    file_id = process_request.file_id
    chunk_size = process_request.chunk_size
    overlap_size = process_request.overlap
    do_reset = process_request.do_reset

    Project_model = ProjectModel(
        db_client=request.app.db_client
    )

    project = await Project_model.get_project_or_create_project(
        project_id=project_id
    )

    process_controller = ProcessController(project_id=project_id)

    file_content = process_controller.get_file_content(file_id=file_id)

    file_chunks = process_controller.process_file_content(file_content=file_content,
                                                          file_id=file_id,
                                                          chunk_size=chunk_size,
                                                          overlap_size=overlap_size)
    if file_chunks is None or len(file_chunks) == 0 :
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "Signal":ResponseSignal.FILE_PROCESSING_FAILD
            }
        )

    file_chunks_recordes= [
        DataChunk(
            chunk_text=chunk.page_content,
            chunk_metadata=chunk.metadata,
            chunk_order=i+1,
            chunk_project_id=project.id
        )
        for i ,chunk in enumerate(file_chunks)
    ]

    chunk_model = ChunkModel(
        db_client=request.app.db_client
    )

    if do_reset == 1 :
        _ = await chunk_model.delete_chunk_by_project_id(
            project_id=project.id
        )

    

    num_records = await chunk_model.insert_many_chunks(chunks=file_chunks_recordes)

    return JSONResponse(
        content={
            "signal":ResponseSignal.FILE_UPLOADED_SUCCESS.value,
            "inserted_chunks":num_records
        }

    )
