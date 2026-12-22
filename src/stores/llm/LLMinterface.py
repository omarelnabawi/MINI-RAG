# ✅ تصحيح: abstractmethod بدل abstractclassmethod
from abc import ABC, abstractmethod


# الـ interface لأي provider بتاع LLM (OpenAI / Cohere ...)
class LLMinterface(ABC):

    # تحديد موديل التوليد
    @abstractmethod
    def set_generation_model(self, model_id: str):
        pass

    # ✅ تصحيح: كانت embedding_size=int يعني القيمة الافتراضية هي كلاس int نفسه! الصح embedding_size: int
    @abstractmethod
    def set_embedding_model(self, model_id: str, embedding_size: int):
        pass

    # ✅ تصحيح: chat_history=[] خطر (mutable default بيتشارك بين كل النداءات)، الصح None
    @abstractmethod
    def generate_text(self, prompt: str, role: str, max_output_tokens: int = None,
                      temperature: float = None,
                      chat_history: list = None):
        pass

    # تحويل النص لفيكتور
    @abstractmethod
    def embed_text(self, text: str, document_type: str = None):
        pass

    # تحويل مجموعة نصوص لفيكتورز في نداءات قليلة (batch)
    @abstractmethod
    def embed_texts(self, texts: list, document_type: str = None):
        pass

    # تكوين رسالة (role + content)
    @abstractmethod
    def construct_prompt(self, prompt: str, role: str):
        pass
