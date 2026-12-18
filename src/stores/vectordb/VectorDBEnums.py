# مفيش أخطاء في الملف ده، بس ضفتلك كومنتات
# استيراد Enum
from enum import Enum


# أنواع الداتابيز المدعومة
class VectorDBType(Enum):
    # Qdrant
    QDRANT = "QDRANT"
    # Chroma (لسه مفيش provider ليها)
    CHROMA = "CHROMA"


# طرق قياس المسافة
class DistanceMethodEnum(Enum):
    # cosine similarity
    COSINE = "cosine"
    # dot product
    DOT = "dot"
