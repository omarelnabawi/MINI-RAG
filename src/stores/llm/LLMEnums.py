# مفيش أخطاء برمجية هنا، سبت الأسماء (DOCUMNET) زي ما هي عشان باقي الملفات بتستخدمها
# استيراد Enum
from enum import Enum


# أسماء الـ providers
class LLmEnum(Enum):
    # OpenAI
    OPENAI = "OPENAI"
    # Cohere
    COHERE = "COHERE"


# الـ roles اللي OpenAI بتفهمها
class OpenAIEnum(Enum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"


# الـ roles اللي Cohere بتفهمها + أنواع الـ embedding
class CoHereEnum(Enum):
    SYSTEM = "SYSTEM"
    USER = "USER"
    # في Cohere الـ assistant اسمه CHATBOT
    ASSISTANT = "CHATBOT"

    # نوع الـ embedding للمستندات
    DOCUMNET = "search_document"
    # نوع الـ embedding للأسئلة
    QUERY = "search_query"


# نوع النص اللي بنعمله embedding (مستند ولا سؤال)
class DocumentTypeEnum(Enum):
    DOCUMNET = "search_document"
    QUERY = "search_query"
