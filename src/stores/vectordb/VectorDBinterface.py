# ✅ تصحيح: abstractclassmethod قديمة ومعناها "classmethod"، إحنا عايزين abstractmethod العادية
from abc import ABC, abstractmethod
from models import RetreivalDocument
from typing import List

# الـ interface الأساسي لأي داتابيز فيكتور (Qdrant / Chroma ...)
class VectorDBInterface(ABC):
    """
    Abstract base class for vector database interfaces.
    """
    # الاتصال بالداتابيز
    @abstractmethod
    def connect(self):
        """
        Connect to the vector database.
        """
        pass

    # قفل الاتصال
    @abstractmethod
    def disconnect(self):
        """
        Disconnect from the vector database.
        """
        pass

    # هل الـ collection موجودة؟
    @abstractmethod
    def is_collection_exists(self, collection_name) -> bool:
        """
        Check if a collection exists in the vector database.
        """
        pass

    # عرض كل الـ collections
    @abstractmethod
    def list_all_collections(self) -> list:
        """
        List all collections in the vector database.
        """
        pass

    # معلومات collection معينة
    @abstractmethod
    def get_collection_info(self, collection_name: str) -> dict:
        """
        Get information about a specific collection from the vector database.
        """
        pass

    # إنشاء collection
    @abstractmethod
    def create_collection(self, collection_name: str,
                          embedding_size: int, do_reset: bool = False):
        """
        Create a new collection in the vector database.
        """
        pass

    # مسح collection
    @abstractmethod
    def delete_collection(self, collection_name: str):
        """
        Delete a collection from the vector database.
        """
        pass

    # إدخال سجل واحد
    @abstractmethod
    def insert_one(self, collection_name: str,
                   text: str, vector: list, metadata: dict = None, record_id: str = None):
        pass

    # إدخال مجموعة سجلات
    @abstractmethod
    def insert_many(self, collection_name: str,
                    texts: list, vectors: list, metadata: list = None, record_ids: list = None,
                    batch_size: int = 50):
        pass

    # بحث بالفيكتور
    @abstractmethod
    def search_by_vector(self, collection_name: str,
                         vector: list, limit: int) -> List[RetreivalDocument]:
        pass
