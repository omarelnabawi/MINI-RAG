# استيراد List عشان نكتب نوع الرجوع في الدوال
from typing import List
# ✅ تصحيح: شلنا "from unittest import result" لأنه import مش مستخدم (اتضاف بالغلط من الـ autocomplete)
from models import RetreivalDocument
# QdrantClient هو الكلاينت الأساسي، و models فيه الكلاسات (Distance, VectorParams, PointStruct)
from qdrant_client import QdrantClient, models
# الـ interface اللي لازم الكلاس ده يمشي عليه
from ..VectorDBinterface import VectorDBInterface
# الـ enum بتاع طرق قياس المسافة (cosine / dot)
from ..VectorDBEnums import DistanceMethodEnum
# مكتبة اللوج عشان نطبع الأخطاء والمعلومات
import logging
# uuid هنستخدمه لو معملناش record_id (Qdrant لازم يبقى ليه id)
import uuid


# كلاس الـ Qdrant وبيورث من الـ interface
class QdrantDB(VectorDBInterface):
    # الكونستركتور: بياخد طريقة المسافة ومسار الداتابيز (local على الهارد)
    def __init__(self, distancemethod: str, db_path: str):
        # الكلاينت لسه مفتوحش، هيتفتح في connect()
        self.client = None
        # مسار فولدر الداتابيز المحلي
        self.db_path = db_path
        # هنحدد نوع المسافة تحت
        self.distancemethod = None
        # ✅ تصحيح: نعمل الـ logger الأول عشان نقدر نستخدمه في أي مكان تحت
        self.logger = logging.getLogger(__name__)

        # لو القيمة cosine
        if distancemethod == DistanceMethodEnum.COSINE.value:
            # نستخدم Distance.COSINE بتاعة qdrant
            self.distancemethod = models.Distance.COSINE
        # لو القيمة dot
        elif distancemethod == DistanceMethodEnum.DOT.value:
            # نستخدم Distance.DOT
            self.distancemethod = models.Distance.DOT
        # ✅ تصحيح: لو القيمة غلط (مثلا كتبتها غلط في .env) نوقف من الأول بدل ما نكتشف الغلط بعدين
        else:
            raise ValueError(f"Unsupported distance method: {distancemethod}")

    # بيفتح الاتصال بالداتابيز
    def connect(self):
        # path= معناه Qdrant شغال local في فولدر مش سيرفر
        self.client = QdrantClient(path=self.db_path)
        # نسجل إن الاتصال تم
        self.logger.info(f"Connected to QdrantDB at {self.db_path}")

    # بيقفل الاتصال
    def disconnect(self):
        # ✅ تصحيح: لو الكلاينت موجود لازم نعمله close() عشان نحرر الـ lock على الفولدر
        if self.client is not None:
            # من غير close ممكن يطلعلك خطأ "already accessed by another instance" وقت إعادة التشغيل
            self.client.close()
        # بعد القفل نخليه None
        self.client = None
        # نسجل إن الاتصال اتقفل
        self.logger.info("Disconnected from QdrantDB")

    # بيشوف الـ collection موجودة ولا لأ
    def is_collection_exists(self, collection_name: str) -> bool:
        # بيرجع True أو False
        return self.client.collection_exists(collection_name=collection_name)

    # بيرجع كل الـ collections
    def list_all_collections(self) -> List:
        # get_collections().collections هي القايمة نفسها
        return self.client.get_collections().collections

    # بيرجع معلومات collection معينة
    def get_collection_info(self, collection_name: str) -> dict:
        # ✅ تصحيح: لو المشروع لسه معملهوش push الـ collection مش موجودة وget_collection بتضرب exception (500)
        if not self.is_collection_exists(collection_name):
            return None
        # ✅ تصحيح: .dict() قديمة (deprecated) في pydantic v2، الصح model_dump()
        return self.client.get_collection(collection_name=collection_name).model_dump()

    # بيعمل collection جديدة
    def create_collection(self, collection_name: str,
                          embedding_size: int, do_reset: bool = False):
        # لو طلبت reset نمسح القديمة الأول
        if do_reset:
            # delete_collection بتتأكد جواها إنها موجودة قبل المسح
            self.delete_collection(collection_name)
        # لو مش موجودة نعملها
        if not self.is_collection_exists(collection_name):
            # ✅ تصحيح (الخطأ الأساسي): الباراميتر اسمه vectors_config مش vectors
            _ = self.client.create_collection(
                collection_name=collection_name,
                # حجم الفيكتور + طريقة المسافة
                vectors_config=models.VectorParams(size=embedding_size,
                                                   distance=self.distancemethod))
            # True يعني اتعملت جديدة
            return True
        # False يعني كانت موجودة قبل كده
        return False

    # بيمسح collection
    def delete_collection(self, collection_name: str):
        # نتأكد إنها موجودة
        if self.is_collection_exists(collection_name):
            # نمسحها
            self.client.delete_collection(collection_name=collection_name)
            # نسجل المسح
            self.logger.info(f"Collection {collection_name} deleted from QdrantDB")

    # بيدخل سجل واحد (نص + فيكتور + ميتاداتا)
    def insert_one(self, collection_name: str,
                   text: str, vector: list, metadata: dict = None, record_id: str = None):
        # لو الـ collection مش موجودة نرجع False
        if not self.is_collection_exists(collection_name):
            # نسجل الخطأ
            self.logger.error(f"Collection {collection_name} does not exist in QdrantDB")
            return False
        # ✅ تصحيح: لو مفيش id نولد واحد، لأن Qdrant لازم يبقى فيه id
        if record_id is None:
            # uuid كـ string مقبول عند Qdrant
            record_id = str(uuid.uuid4())
        try:
            # ✅ تصحيح: بدل upload_records و models.Record (قديمين) نستخدم upsert و PointStruct
            _ = self.client.upsert(
                collection_name=collection_name,
                points=[
                    models.PointStruct(
                        # ✅ تصحيح: id قيمة واحدة مش list ([record_id] كانت غلط)
                        id=record_id,
                        # الفيكتور نفسه
                        vector=vector,
                        # الداتا المصاحبة: النص والميتاداتا
                        payload={"metadata": metadata, "text": text}
                    )
                ]
            )
        # لو حصل أي خطأ
        except Exception as e:
            # ✅ تصحيح: الرسالة كانت بتقول batch وإحنا في insert_one
            self.logger.error(f"Error occurred while inserting record: {e}")
            return False
        # نجح
        return True

    # بيدخل مجموعة سجلات على دفعات
    def insert_many(self, collection_name: str,
                    texts: list, vectors: list, metadata: list = None, record_ids: list = None,
                    batch_size: int = 50):
        # لو مفيش ميتاداتا نعمل None لكل نص
        if metadata is None:
            metadata = [None] * len(texts)
        # لو مفيش ids نعمل أرقام من 0
        if record_ids is None:
            record_ids = list(range(0, len(texts)))
        # نمشي على الداتا في دفعات حجمها batch_size
        for i in range(0, len(texts), batch_size):
            # نهاية الدفعة الحالية
            batch_end = i + batch_size

            # نقطع كل list على حسب الدفعة
            batch_texts = texts[i:batch_end]
            batch_vectors = vectors[i:batch_end]
            batch_metadata = metadata[i:batch_end]
            batch_record_ids = record_ids[i:batch_end]
            # نبني النقاط (points) بتاعة الدفعة
            batch_records = [
                # ✅ تصحيح: PointStruct بدل Record
                models.PointStruct(
                    id=batch_record_ids[x],
                    vector=batch_vectors[x],
                    payload={"metadata": batch_metadata[x], "text": batch_texts[x]})
                for x in range(len(batch_texts))
            ]

            try:
                # نرفع الدفعة (upsert: لو الـ id موجود يتحدث، لو لأ يتضاف)
                _ = self.client.upsert(
                    collection_name=collection_name,
                    points=batch_records)
            # لو حصل خطأ
            except Exception as e:
                # نسجله ونرجع False
                self.logger.error(f"Error occurred while uploading batch: {e}")
                return False
        # كل الدفعات نجحت
        return True

    # بيدور على أقرب فيكتورز للفيكتور اللي بعتّه
    def search_by_vector(self, collection_name: str,
                         vector: list, limit: int = 5):
        # ✅ تصحيح: لو الـ collection مش موجودة query_points بتضرب exception (500)، نرجع None والراوت يرجع VECTORDB_SEARCH_ERROR
        if not self.is_collection_exists(collection_name):
            return None
        # ✅ تصحيح: client.search اتشالت/deprecated في النسخ الجديدة، البديل query_points (qdrant-client >= 1.10)
        results = self.client.query_points(
            collection_name=collection_name,
            # الفيكتور اللي بندور بيه
            query=vector,
            # عدد النتايج
            limit=limit
        )
        if not results :
            # ✅ تصحيح: كانت "None" لوحدها من غير return فمكانتش بتعمل أي حاجة
            return None

        # query_points بترجع object فيه .points وهي نفس شكل نتايج search القديمة
        return [
            RetreivalDocument(**{
                "score": point.score,
                "text": point.payload["text"]
            })
            for point in results.points
        ]
