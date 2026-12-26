# ✅ تصحيح: select بقت من sqlalchemy بدل "from select import select" لأن دي مكتبة sockets في Python ومبتعملش query
from sqlalchemy import select

# ✅ تصحيح: شلنا imports الـ ObjectId و DataBaseEnum لأنهم بتوع MongoDB، والـ ids في Postgres أرقام عادية
from .BaseDataModel import BaseDataModel
from .db_schemes import Asset


class AssetModel(BaseDataModel):
    # ✅ تصحيح: شلنا self.collection لأن مفيش collections في Postgres، وself.db_client بيتحط في BaseDataModel
    def __init__(self,db_client:object):
            super().__init__(db_client=db_client)

    @classmethod
    async def create_instance(cls,db_client:object):
            instance=cls(db_client)
            return instance

    async def create_asset(self, asset: Asset):
        async with self.db_client() as session:
            # ✅ تصحيح: شلنا session.commit() اللي كانت بعد البلوك لأن session.begin() بتعمل commit لوحدها
            async with session.begin():
                session.add(asset)
            await session.refresh(asset)
        return asset

    # ✅ تصحيح: asset_project_id بقى int لأن العمود Integer، و asset_type بقى str إجباري لأن القيمة الافتراضية كانت النوع str نفسه
    async def get_all_project_assets(self,asset_project_id:int,asset_type:str):
        # ✅ تصحيح: شلنا session.begin() لأن دي قراءة بس ومفيش حاجة محتاجة commit
        async with self.db_client() as session:
            query=select(Asset).where(
                Asset.asset_project_id==asset_project_id,
                Asset.asset_type==asset_type
            )
            result=await session.execute(query)
            records=result.scalars().all()
        return records

    # ✅ تصحيح: asset_project_id بقى int لأن asyncpg بيرفض نص مكان عمود Integer
    async def get_asset_record(self,asset_project_id:int,asset_name:str):
        # ✅ تصحيح: شلنا session.begin() لأن دي قراءة بس ومفيش حاجة محتاجة commit
        async with self.db_client() as session:
            query=select(Asset).where(
                Asset.asset_project_id==asset_project_id,
                Asset.asset_name==asset_name
            )
            result=await session.execute(query)
            record=result.scalar_one_or_none()
        # ✅ تصحيح: ضفنا return لأن الدالة كانت بترجع None دايما، فالـ process كان بيرد FILE_ID_ERROR حتى لو الملف موجود
        return record
