# ✅ تصحيح: شلنا imports الـ ObjectId و InsertOne و DataBaseEnum لأنهم بتوع MongoDB ومبقوش مستخدمين
from .BaseDataModel import BaseDataModel
from .db_schemes import DataChunk
# ✅ تصحيح: select بقت من sqlalchemy مباشرة لأن sqlalchemy.future مسار قديم، وشلنا func لأنها مش مستخدمة
from sqlalchemy import select,delete


class ChunkModel(BaseDataModel):
    # ✅ تصحيح: شلنا self.db_client=db_client لأن BaseDataModel بيعملها أصلا
    def __init__(self,db_client:object):
        super().__init__(db_client=db_client)

    @classmethod
    async def create_instance(cls,db_client:object):
         instance=cls(db_client)
         # ✅ تصحيح: شلنا await instance.init_collection() لأن الدالة اتمسحت (كانت بتدي AttributeError)، والجداول بيعملها Alembic
         return instance

    async def create_chunk(self,chunk:DataChunk):
        async with self.db_client() as session:
            # ✅ تصحيح: شلنا session.commit() اللي كانت بعد البلوك لأن session.begin() بتعمل commit لوحدها
            async with session.begin():
                session.add(chunk)
            await session.refresh(chunk)
        return chunk

    # ✅ تصحيح: chunk_id بقى int لأن العمود Integer مش ObjectId
    async def get_chunks_by_file_id(self,chunk_id:int):
        # ✅ تصحيح: شلنا session.begin() لأن دي قراءة بس ومفيش حاجة محتاجة commit
        async with self.db_client() as session:
            result=await session.execute(select(DataChunk).where(DataChunk.chunk_id==chunk_id))
            chunk=result.scalar_one_or_none()
        return chunk

    async def insert_many_chunks(self,chunks:list,batch_size:int=100):
        async with self.db_client() as session:
            async with session.begin():
                # ✅ تصحيح: بقينا نضيف على دفعات لأن batch_size كان باراميتر مش مستخدم
                for i in range(0,len(chunks),batch_size):
                    session.add_all(chunks[i:i+batch_size])
                    # ✅ إضافة: flush بيبعت الدفعة للداتابيز، والـ commit واحد في الآخر عشان يا كله يتحفظ يا مفيش
                    await session.flush()
            # ✅ تصحيح: شلنا session.refresh(chunks) لأنها بتقبل object واحد مش list وكانت بتدي UnmappedInstanceError
        return len(chunks)

    # ✅ تصحيح: project_id بقى int بدل ObjectId لأن العمود Integer
    async def delete_chunks_by_project_id(self,project_id:int):
        async with self.db_client() as session:
            # ✅ تصحيح: شلنا session.commit() اللي جوه البلوك لأن session.begin() بتعمل commit لوحدها
            async with session.begin():
                await session.execute(delete(DataChunk).where(DataChunk.chunk_project_id==project_id))
        return True

    # ✅ تصحيح: project_id بقى int بدل ObjectId لأن العمود Integer
    async def get_projects_chuncks(self,project_id:int,page_no:int=1,
                                  page_size:int=50):
        # ✅ تصحيح: شلنا session.begin() لأن دي قراءة بس ومفيش حاجة محتاجة commit
        async with self.db_client() as session:
            query=(
                select(DataChunk)
                .where(DataChunk.chunk_project_id==project_id)
                # ✅ إضافة: order_by لأن Postgres مش بيضمن ترتيب من غيرها، فالصفحات ممكن تكرر chunks أو تفوّت chunks
                .order_by(DataChunk.chunk_id)
                .offset((page_no-1)*page_size)
                .limit(page_size)
            )
            result=await session.execute(query)
            records=result.scalars().all()
        return records
