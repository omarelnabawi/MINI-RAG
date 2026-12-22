from .BaseDataModel import BaseDataModel
from .db_schemes import DataChunk
from .enums import DataBaseEnum
from bson.objectid import ObjectId
from pymongo import InsertOne
class ChunkModel(BaseDataModel):
    def __init__(self,db_client:object):
        super().__init__(db_client=db_client)
        self.collection=self.db_client[DataBaseEnum.COLLECTION_CHUNK_NAME.value]

    @classmethod
    async def create_instance(cls,db_client:object):
         instance=cls(db_client)
         await instance.init_collection()
         return instance
    
    async def init_collection(self):
        all_collections= await self.db_client.list_collection_names()
        # ✅ تصحيح: كان بيشيك على collection الـ projects بدل الـ chunks، فالـ indexes بتاعة الـ chunks مكانتش بتتعمل
        if DataBaseEnum.COLLECTION_CHUNK_NAME.value not in all_collections:
                    self.collection=self.db_client[DataBaseEnum.COLLECTION_CHUNK_NAME.value]
                    indexes=DataChunk.get_indexs()
                    for index in indexes:
                        await self.collection.create_index(
                                index["key"],
                                name=index["name"],
                                unique=index["unique"]
                        )
    async def create_chunk(self,chunk:DataChunk):
        # ✅ تصحيح: by_alias + exclude_unset عشان منخزنش "id": null في Mongo (زي create_project)
        result=await self.collection.insert_one(chunk.dict(by_alias=True, exclude_unset=True))
        # ✅ تصحيح: الحقل اسمه id (والـ alias بتاعه _id)، chunk._id مش حقل في الموديل
        chunk.id=result.inserted_id
        return chunk
    async def get_chunks_by_file_id(self,chunk_id:str):
        result=await self.collection.find_one({
            # ✅ تصحيح: مفيش حقل اسمه chunk_id في Mongo، الـ id بيتخزن في _id
            "_id":ObjectId(chunk_id)
        })
        if result:
            return DataChunk(**result)
        return None
    async def insert_many_chunks(self,chunks:list,batch_size:int=100):
        
        for i in range(0,len(chunks),batch_size):
            batch=chunks[i:i+batch_size]
            
            operations=[
                        # ✅ تصحيح: by_alias + exclude_unset عشان كل chunk كانت بتتخزن ومعاها "id": null
                        InsertOne(chunk.dict(by_alias=True, exclude_unset=True))
                        for chunk in batch]
            await self.collection.bulk_write(operations,ordered=False)
        return len(chunks)
  
    async def delete_chunks_by_project_id(self,project_id:ObjectId):
        result=await self.collection.delete_many({
            "chunk_project_id":project_id
        })
        return result.deleted_count

    async def get_projects_chuncks(self,project_id:ObjectId,page_no:int=1,
                                  page_size:int=50):
         records=await self.collection.find(
                    {"chunk_project_id":project_id}).skip(
                (page_no-1)*page_size).limit(page_size).to_list(length=None)
         return [
              DataChunk(**record)
              for record in records
         ]