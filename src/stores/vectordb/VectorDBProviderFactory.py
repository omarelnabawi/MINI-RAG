# ⚠️ اتأكد إن Settings متصدرة من helpers/__init__.py، لو لأ خليها: from helpers.config import Settings
from helpers import Settings
# كلاس Qdrant من فولدر providers
from .providers import QdrantDB
# enum أنواع الداتابيز
from .VectorDBEnums import VectorDBType
# BaseController فيه get_database_path
from controllers.BaseController import BaseController


# المصنع اللي بيعمل الداتابيز المطلوبة حسب الإعدادات
class VectorDBProviderFactory:
    # بياخد الإعدادات
    def __init__(self, settings: Settings):
        # نخزن الإعدادات
        self.settings = settings
        # عشان نستخدم get_database_path
        self.base_controller = BaseController()

    # بيرجع object الداتابيز حسب اسم الـ provider
    def create(self, provider: str):
        # لو الـ provider هو QDRANT
        if provider == VectorDBType.QDRANT.value:
            # بنجيب المسار الكامل لفولدر الداتابيز
            db_path = self.base_controller.get_database_path(self.settings.VECTORDATABASE_QDRANT_DB_PATH)
            # نرجع كائن QdrantDB
            return QdrantDB(
                distancemethod=self.settings.VECTORDATABASE_DISTANCE_METHOD,
                db_path=db_path
            )
        # ✅ تصحيح: بدل ما نرجع None ونكتشف الغلط بعدين في main (AttributeError)، نوضح السبب
        raise ValueError(f"Unsupported vector DB provider: {provider}")
