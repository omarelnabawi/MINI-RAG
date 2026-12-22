# مفيش أخطاء فعلية هنا، بس ضفتلك كومنتات وحماية صغيرة في shutdown
# الراوتات
from Routes import base, data, NLP
# FastAPI
from fastapi import FastAPI
# كلاينت Mongo الـ async
from motor.motor_asyncio import AsyncIOMotorClient
# دالة الإعدادات
from helpers.config import get_settings
# المصانع
from stores import LLMProviderFactory, VectorDBProviderFactory
from stores.vectordb.templates import TemplatesParser
# التطبيق
app = FastAPI()


# بتشتغل لما السيرفر يبدأ
async def startup_span():
    # نقرا الإعدادات من .env
    settings = get_settings()
    # نحط الكلاينتات على app عشان كل راوت يوصلها بـ request.app
    app.mongo_conn = AsyncIOMotorClient(settings.MONGODB_URL)
    # الداتابيز بتاعة Mongo
    app.db_client = app.mongo_conn[settings.MONGODB_DATABASE]

    # مصنع الـ LLM
    llm_provider_factory = LLMProviderFactory(settings)
    # مصنع الـ vector db
    vector_db_provider_factory = VectorDBProviderFactory(settings)
    # كلاينت التوليد
    app.generation_client = llm_provider_factory.create(provider=settings.GENERATION_BACKEND)
    # تحديد موديل التوليد
    app.generation_client.set_generation_model(model_id=settings.GENERATION_MODEL_ID)
    # كلاينت الـ embedding
    app.embedding_client = llm_provider_factory.create(provider=settings.EMBEDDING_BACKEND)
    # تحديد موديل الـ embedding وحجمه
    app.embedding_client.set_embedding_model(model_id=settings.EMBEDDING_MODEL_ID,
                                             embedding_size=settings.EMBEDDING_MODEL_SIZE)
    # كلاينت الـ vector db
    app.vector_db_client = vector_db_provider_factory.create(provider=settings.VECTORDATABASE_BACKEND)
    # نفتح الاتصال
    app.vector_db_client.connect()

    app.templates_parser = TemplatesParser(language=settings.DEFAULT_LANGUAGE, Default_language=settings.DEFAULT_LANGUAGE)


# بتشتغل لما السيرفر يقفل
async def shutdown_span():
    # نقفل Mongo
    app.mongo_conn.close()
    # نقفل Qdrant (دلوقتي بيعمل close فعلي)
    app.vector_db_client.disconnect()

# نسجل دالة البداية
app.router.on_startup.append(startup_span)
# نسجل دالة النهاية
app.router.on_shutdown.append(shutdown_span)

# نضيف الراوتات
app.include_router(base.base_router)
app.include_router(data.data_router)
app.include_router(NLP.nlp_router)
