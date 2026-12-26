# ✅ تصحيح: شلنا import الـ DataBaseEnum لأنه كان لأسماء collections بتاعة MongoDB
from .BaseDataModel import BaseDataModel
from .db_schemes import Project
# ✅ تصحيح: select بقت من sqlalchemy مباشرة لأن sqlalchemy.future مسار قديم
from sqlalchemy import select,func


class ProjectModel(BaseDataModel):
    # ✅ تصحيح: شلنا self.collection لأن مفيش collections في Postgres، وself.db_client بيتحط في BaseDataModel
    def __init__(self,db_client:object):
        super().__init__(db_client=db_client)

    @classmethod
    async def create_instance(cls,db_client:object):
         # ✅ تصحيح: شلنا سطر init_collection المتعلق لأن الجداول بيعملها Alembic
         instance=cls(db_client)
         return instance

    async def create_project(self, project: Project):
        async with self.db_client() as session:
            # ✅ تصحيح: شلنا session.commit() اللي كانت بعد البلوك لأن session.begin() بتعمل commit لوحدها
            async with session.begin():
                session.add(project)
            await session.refresh(project)
        return project

    # ✅ تصحيح: project_id بقى int لأن العمود Integer
    async def get_project_or_create_one(self,project_id:int):
        async with self.db_client() as session:
            async with session.begin():
                query=select(Project).where(Project.project_id==project_id)
                project=(await session.execute(query)).scalar_one_or_none()
                if project is None:
                    project=Project(project_id=project_id)
                    # ✅ تصحيح: بنضيف في نفس الـ session بدل create_project لأنها كانت بتفتح connection تانية والأولى لسه محجوزة
                    session.add(project)
        # ✅ تصحيح: return واحدة بعد ما البلوك يخلص، عشان المشروع يرجع بعد ما الـ commit يتم فعلا
        return project

    async def get_all_projects(self,page:int=1,page_size:int=10):
        # ✅ تصحيح: شلنا session.begin() لأن دي قراءة بس ومفيش حاجة محتاجة commit
        async with self.db_client() as session:
            total_documents=(await session.execute(
                select(func.count(Project.project_id))
            )).scalar_one()

            total_pages=total_documents//page_size
            if total_documents%page_size>0:
                total_pages+=1

            # ✅ إضافة: order_by لأن Postgres مش بيضمن ترتيب ثابت بين الصفحات من غيرها
            query=select(Project).order_by(Project.project_id).offset((page-1)*page_size).limit(page_size)
            # ✅ تصحيح: الأقواس حوالين await لأن scalars() كانت بتتنادى على coroutine قبل ما يتنفذ (AttributeError)
            projects=(await session.execute(query)).scalars().all()
        # ✅ تصحيح: رجعنا total_pages مع projects زي نسخة MongoDB لأنها كانت بتتحسب ومش بترجع
        return projects,total_pages
