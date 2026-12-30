from .BaseDataModel import BaseDataModel
from .db_schemas import db_schema
from .enums.DataBaseEnum import DataBaseEnum

class ProjectModel(BaseDataModel):

    def __init__(self, db_client):
        super().__init__(db_client=db_client)

        self.collection = self.db_client[DataBaseEnum.COLLERCTION_PROJECT_NAME.value]

    async def create_project(self,db_schema:db_schema):

        result = await self.collection.insert_one(db_schema.dict(by_alias=True , exclude_unset=True))
        db_schema._id = result.inserted_id

        return db_schema

    async def get_project_or_create_project(self,project_id:str):

        record = await self.collection.find_one({
            "project_id":project_id
        })

        if record is None :
            # create new Project
            project = db_schema(project_id=project_id)
            project = await self.create_project(db_schema=project)

            return project

        return db_schema(**record)

    async def get_all_project(self,page_number : int=1 , page_size : int=10):

        total_documents = await self.collection.count_documents({})

        total_page = total_documents // page_size 
        if total_documents % page_size > 0 :
            total_page += 1 

        curser = self.collection.find().skip((page_number - 1) * page_size).limit(page_size)
        projects = []
        async for document in curser:
            projects.append(
                db_schema(**document)
            )

        return projects , total_page


