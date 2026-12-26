# مفيش أخطاء فعلية هنا، بس ضفتلك كومنتات وحماية صغيرة في shutdown
# الراوتات
from Routes import base, data, NLP
# FastAPI
from fastapi import FastAPI
# دالة الإعدادات
from helpers.config import get_settings
# المصانع
from stores import LLMProviderFactory, VectorDBProviderFactory
from stores.vectordb.templates.templates_parser import TemplatesParser
# ✅ تصحيح: async_sessionmaker بدل sessionmaker لأنها المخصصة للـ async في SQLAlchemy 2
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
# ✅ إضافة: URL عشان نبني عنوان الاتصال بأمان
from sqlalchemy.engine import URL
# التطبيق
app = FastAPI()


# بتشتغل لما السيرفر يبدأ
async def startup_span():
    # نقرا الإعدادات من .env
    settings = get_settings()
    # ✅ تصحيح: URL.create بدل f-string لأن الباسورد لو فيه رموز زي @ أو / كان هيكسر العنوان
    postgres_conn = URL.create(
        drivername="postgresql+asyncpg",
        username=settings.POSTGRES_USERNAME,
        password=settings.POSTGRES_PASSWORD,
        host=settings.POSTGRES_HOST,
        port=settings.POSTGRES_PORT,
        database=settings.POSTGRES_MAIN_DATABASE,
    )
    # ✅ تصحيح: صلحنا اسم المتغير (كان poostgres_conn)
    app.db_engine = create_async_engine(postgres_conn)

    # ✅ تصحيح: شلنا class_=AsyncSession لأن async_sessionmaker بتستخدمها لوحدها
    app.db_client = async_sessionmaker(app.db_engine, expire_on_commit=False)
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
    # ✅ تصحيح: ضفنا await لأن dispose() في الـ async engine هي coroutine، ومن غيرها اتصالات Postgres مش بتتقفل
    await app.db_engine.dispose()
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
