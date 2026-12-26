# أدوات FastAPI
from fastapi import APIRouter, Request, status
# للرد بـ JSON
from fastapi.responses import JSONResponse
# شكل الـ request body
from .schema import PushRequest,SearchRequest
# الموديلات
from models import ProjectModel, ChunkModel
# الكنترولر
from controllers import NLPController
# إشارات الرد
from models import response_signal
# اللوج
import logging

# logger بتاع uvicorn
logger = logging.getLogger("uvicorn.error")
import json

# الراوتر بتاع الـ NLP
nlp_router = APIRouter(
    prefix="/api/v1/nlp",
    tags=["NLP", "V1"]
)


# endpoint بيرفع كل chunks المشروع للـ vector db
@nlp_router.post("/index/push/{project_id}")
async def push_index(request: Request, project_id: int, push_request: PushRequest):

    # موديل المشروع
    project_model = await ProjectModel.create_instance(
        db_client=request.app.db_client)

    # موديل الـ chunks
    chunk_model = await ChunkModel.create_instance(
        db_client=request.app.db_client
    )
    # نجيب المشروع أو نعمله
    project = await project_model.get_project_or_create_one(
        project_id=project_id)

    # لو المشروع مش موجود
    if not project:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "signal": response_signal.PROJECT_NOT_FOUND_ERROR.value
            }
        )
    # نعمل الكنترولر بالكلاينتات اللي اتعملت في main
    nlp_controller = NLPController(
        vector_db_client=request.app.vector_db_client,
        generation_client=request.app.generation_client,
        embedding_client=request.app.embedding_client,
        # ✅ تصحيح: NLPController بقى محتاج templates_parser (باراميتر إجباري)، من غيره بيضرب TypeError
        templates_parser=request.app.templates_parser
    )
    # علامة استمرار القراءة
    has_records = True
    # رقم الصفحة
    page_no = 1
    # عداد الـ chunks اللي اتدخلت
    inserted_items_count = 0
    # بداية الـ ids
    idx = 0

    # نقرا الـ chunks صفحة صفحة
    while has_records:
        # نجيب صفحة
        page_chunks = await chunk_model.get_projects_chuncks(project_id=project.project_id, page_no=page_no)
        # لو فيها داتا نروح للصفحة اللي بعدها
        if len(page_chunks):
            page_no += 1

        # لو خلصت الصفحات نوقف
        if not page_chunks or len(page_chunks) == 0:
            has_records = False
            break

        # ids للـ chunks دي
        chunks_ids = list(range(idx, idx + len(page_chunks)))
        # نزود idx للصفحة الجاية
        idx += len(page_chunks)


        # ✅ تصحيح (خطأ أساسي): شلنا await لأن index_into_vector_db دالة عادية بترجع bool
        # (await على bool بيدي TypeError: object bool can't be used in 'await' expression)
        is_inserted = nlp_controller.index_into_vector_db(
            project=project,
            chunks=page_chunks,
            # نمسح الـ collection مع أول صفحة بس، وإلا كل صفحة هتمسح اللي قبلها
            do_reset=push_request.do_reset if page_no == 2 else 0,
            chunks_ids=chunks_ids
        )

        # لو الإدخال فشل
        if not is_inserted:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    "signal": response_signal.INSERT_INTO_VECTORDB_ERROR.value
                })
        # نزود العداد
        inserted_items_count += len(page_chunks)
    # نجاح
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "signal": response_signal.INSERT_INTO_VECTORDB_SUCCESS.value,
            # ✅ إضافة: العداد كان بيتحسب ومش بيتبعت
            "inserted_items_count": inserted_items_count
        })


#-------------------------------------------------------------
@nlp_router.get("/index/info/{project_id}")
async def get_project_index_info(request:Request,project_id:int):
    # موديل المشروع
    project_model = await ProjectModel.create_instance(
            db_client=request.app.db_client)
    # نجيب المشروع أو نعمله
    project = await project_model.get_project_or_create_one(
            project_id=project_id)   
    # نعمل الكنترولر بالكلاينتات اللي اتعملت في main
    nlp_controller = NLPController(
        vector_db_client=request.app.vector_db_client,
        generation_client=request.app.generation_client,
        embedding_client=request.app.embedding_client,
        # ✅ تصحيح: NLPController بقى محتاج templates_parser (باراميتر إجباري)، من غيره بيضرب TypeError
        templates_parser=request.app.templates_parser
    )
    collection_info=nlp_controller.get_vector_db_collection_info(project=project)

    return JSONResponse(
        content={"signal":response_signal.VECTORDB_COLLECTION_RETRIEVED.value,
                 "collection_info":collection_info}
    )

@nlp_router.post("/index/search/{project_id}")
async def search_index(request:Request,project_id:int,search_request:SearchRequest):
    project_model=await ProjectModel.create_instance(
        db_client=request.app.db_client
    )
        # نجيب المشروع أو نعمله
    project = await project_model.get_project_or_create_one(
            project_id=project_id)   
    # نعمل الكنترولر بالكلاينتات اللي اتعملت في main
    nlp_controller = NLPController(
        vector_db_client=request.app.vector_db_client,
        generation_client=request.app.generation_client,
        embedding_client=request.app.embedding_client,
        templates_parser=request.app.templates_parser
    )
    results=nlp_controller.search_vector_db_collection(project=project,text=search_request.text,
                                                       limit=search_request.limit)
    if not results:
        return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    "signal": response_signal.VECTORDB_SEARCH_ERROR.value
                }) 
    return JSONResponse(
                    status_code=status.HTTP_200_OK,
                    content={
                        "signal": response_signal.VECTORDB_SEARCH_SUCCESS.value,
                        "results":[result.dict() for result in results]
                    })

@nlp_router.post("/index/answer/{project_id}")
async def answer_rag_question(request:Request,project_id:int,search_request:SearchRequest):

    project_model=await ProjectModel.create_instance(
        db_client=request.app.db_client
    )
        # نجيب المشروع أو نعمله
    project = await project_model.get_project_or_create_one(
            project_id=project_id)   
    # نعمل الكنترولر بالكلاينتات اللي اتعملت في main
    nlp_controller = NLPController(
        vector_db_client=request.app.vector_db_client,
        generation_client=request.app.generation_client,
        embedding_client=request.app.embedding_client,
        templates_parser=request.app.templates_parser
    )
    answer,full_prompt,chat_history,retreved_documents=nlp_controller.answer_rag_question(project=project,query=search_request.text,limit=search_request.limit)
    if not answer:
        return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    "signal": response_signal.RAG_ANSWER_ERROR.value
                }) 
    return JSONResponse(
                    status_code=status.HTTP_200_OK,
                    content={
                        "signal": response_signal.RAG_ANSWER_SUCCESS.value,
                        "answer":answer,
                        "full_prompt":full_prompt,
                        # ✅ تصحيح: الرسايل في chat_history أصلا dicts (من construct_prompt) مش pydantic، فـ .dict() كانت بتدي AttributeError
                        "chat_history":chat_history,
                        "retreved_documents":[doc.dict() for doc in retreved_documents]
                    })