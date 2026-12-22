# الـ BaseController الأساسي
from .BaseController import BaseController
# موديلات الداتا
from models import Project, DataChunk,RetreivalDocument
# أنواع للـ type hints
from typing import List
# نوع المستند (document / query) للـ embedding
from stores.llm.LLMEnums import DocumentTypeEnum
# ✅ إضافة: لوج عشان نعرف سبب أي فشل
import logging
import json

# الكنترولر المسؤول عن كل حاجة تخص الـ NLP والـ vector db
class NLPController(BaseController):
    # بياخد الكلاينتات التلاتة من app.state في main
    def __init__(self, vector_db_client, generation_client, embedding_client,templates_parser):
        # نشغل الـ BaseController الأول
        super().__init__()
        # كلاينت الـ vector db
        self.vector_db_client = vector_db_client
        # كلاينت التوليد
        self.generation_client = generation_client
        # كلاينت الـ embedding
        self.embedding_client = embedding_client
        # اللوجر
        self.logger = logging.getLogger(__name__)
        # محلل القوالب
        self.templates_parser = templates_parser

    # اسم الـ collection لكل مشروع
    def create_collection_name(self, project_id: str):
        return f"Collection_{project_id}".strip()

    # مسح collection المشروع
    def reset_vector_db_collection(self, project: Project):
        collection_name = self.create_collection_name(project_id=project.project_id)
        return self.vector_db_client.delete_collection(collection_name=collection_name)

    # جلب معلومات collection المشروع
    def get_vector_db_collection(self, project: Project):
        collection_name = self.create_collection_name(project_id=project.project_id)
        collection_info = self.vector_db_client.get_collection_info(collection_name)
        return collection_info

    # ⚠️ الدالة دي sync (مش async) فلازم نناديها من الراوت من غير await
    def index_into_vector_db(self, project: Project, chunks: List[DataChunk],
                             chunks_ids: List[int], do_reset: bool = False):
        # اسم الـ collection
        collection_name = self.create_collection_name(project_id=project.project_id)

        # نجيب النصوص من الـ chunks
        texts = [c.chunk_text for c in chunks]

        # نجيب الميتاداتا
        metadata = [c.chunk_metadata for c in chunks]

        # نحول كل النصوص لفيكتورز في نداء واحد (batch) بدل نداء لكل chunk
        vectors = self.embedding_client.embed_texts(texts=texts,
                                                    document_type=DocumentTypeEnum.DOCUMNET.value)

        # ✅ إضافة: لو الـ embedding فشل نوقف قبل ما نبعت None لـ Qdrant
        if not vectors or len(vectors) != len(texts):
            self.logger.error("Embedding failed for one or more chunks")
            return False

        # نعمل الـ collection (ولو do_reset نمسح القديمة)
        _ = self.vector_db_client.create_collection(
            collection_name=collection_name,
            embedding_size=self.embedding_client.embedding_model_size,
            do_reset=do_reset
        )

        # ✅ تصحيح (خطأ أساسي): الباراميتر اسمه texts مش text
        is_inserted = self.vector_db_client.insert_many(
            collection_name=collection_name,
            texts=texts,
            metadata=metadata,
            vectors=vectors,
            record_ids=chunks_ids
        )

        # ✅ تصحيح: كنا بنرجع True دايما حتى لو الإدخال فشل، فالراوت مكانش بيعرف
        return is_inserted
    # بتجيب معلومات الـ collection بتاعة المشروع من Qdrant
    def get_vector_db_collection_info(self, project: Project):
        # نجيب اسم الـ collection بنفس الطريقة اللي استخدمناها وقت الإنشاء
        collection_name = self.create_collection_name(project_id=project.project_id)
        # ✅ تصحيح: بنسأل الـ vector db نفسها مش الـ project
        collection_info = self.vector_db_client.get_collection_info(collection_name=collection_name)
        # ✅ تحويل النتيجة لـ JSON عادي، لأنها فيها Enums وكائنات JSONResponse مش بيعرف يحولها
        return json.loads(json.dumps(collection_info, default=lambda x: x.__dict__))

    def search_vector_db_collection(self,project:Project,text:str,limit:int=10):

        #get collection name
        collection_name=self.create_collection_name(project_id=project.project_id)

        #get text embedding vector
        vector=self.embedding_client.embed_text(text=text,
                                             document_type=DocumentTypeEnum.QUERY.value)

        if not vector or len(vector)==0:
            return False

        #so search
        results=self.vector_db_client.search_by_vector(
            collection_name=collection_name,
            vector=vector,
            limit=limit
        )
        if not results:
            return False
        return results

    def answer_rag_question(self,project:Project,query:str,limit:int=10):

        answer,full_prompt,chat_history=None,None,None
        #search in vector db
        retreved_documents=self.search_vector_db_collection(project=project,text=query,limit=limit)

        if not retreved_documents:
            # ✅ تصحيح: الراوت بيفك 4 قيم، فـ return None كانت بتدي TypeError (500) بدل RAG_ANSWER_ERROR
            return None,None,None,None

        #convert to RetreivalDocument
        system_prompt=self.templates_parser.get(group="rag",key="system_prompt")
        
        #documents_prompts=[]
        #for idx,doc in enumerate(retreved_documents):
       #     documents_prompts.append(
      #          self.templates_parser.get("rag",
     #                                     "document_prompt",
       #                                   vars={"document_number":idx+1,
      #                                          "document_content":doc.text})
     #       )

        documents_prompts="\n".join([
            self.templates_parser.get("rag",
                                          "document_prompt",
                                          vars={"document_number":idx+1,
                                                "document_content":doc.text})
           for idx,doc in enumerate(retreved_documents)
        ])
        
        # ✅ تصحيح: سؤال المستخدم مكانش بيتبعت للموديل خالص، دلوقتي بنحطه في الـ footer
        # (وشلنا {answer} اللي كان بيطلع حرفيا في البرومبت)
        footer_prompt=self.templates_parser.get(group="rag",key="footer_prompt",vars={"query":query})

        chat_history=[
            # ✅ تصحيح: الباراميتر اسمه role مش content، كان بيدي TypeError
            self.generation_client.construct_prompt(prompt=system_prompt,role=self.generation_client.enums.SYSTEM.value)

        ]
        
        full_prompt="\n\n".join([documents_prompts,footer_prompt])

        answer=self.generation_client.generate_text(
            prompt=full_prompt,
            # ✅ تصحيح: role باراميتر إجباري في generate_text، من غيره بيدي TypeError
            role=self.generation_client.enums.USER.value,
            chat_history=chat_history,
        )
        return answer,full_prompt,chat_history,retreved_documents