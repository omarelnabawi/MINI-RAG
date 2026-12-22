# roles و أنواع الـ embedding بتاعة Cohere
from ..LLMEnums import CoHereEnum, DocumentTypeEnum
# الـ interface
from ..LLMinterface import LLMinterface
# اللوج
import logging
# مكتبة cohere
import cohere


# provider بتاع Cohere
class CoHereProvider(LLMinterface):

    # الكونستركتور
    def __init__(self, api_key: str,
                 default_input_max_characters: int = 1000,
                 default_generation_max_output_tokens: int = 1000,
                 default_generation_temprature: float = .1):

        # مفتاح الـ API
        self.api_key = api_key

        # الإعدادات الافتراضية
        self.default_input_max_characters = default_input_max_characters
        self.default_generation_max_output_tokens = default_generation_max_output_tokens
        self.default_generation_temprature = default_generation_temprature

        # موديل التوليد
        self.generation_model_id = None

        # موديل الـ embedding وحجمه
        self.embedding_model_id = None
        self.embedding_model_size = None

        # كلاينت Cohere (النسخة v1)
        self.client = cohere.Client(api_key=self.api_key)

        self.enums=CoHereEnum
        # اللوجر
        self.logger = logging.getLogger(__name__)

    # نقص النص لأول N حرف
    def process_text(self, text: str):
        return text[:self.default_input_max_characters].strip()

    # تحديد موديل التوليد
    def set_generation_model(self, model_id: str):
        self.generation_model_id = model_id

    # ✅ تصحيح: embedding_size: int (كانت =int)
    def set_embedding_model(self, model_id: str, embedding_size: int):
        self.embedding_model_id = model_id
        self.embedding_model_size = embedding_size

    # توليد نص
    def generate_text(self, prompt: str, role: str, max_output_tokens: int = None,
                      temperature: float = None,
                      chat_history: list = None):
        # نتأكد من الكلاينت
        if not self.client:
            # ✅ تصحيح: الرسالة كانت بتقول OpenAI وإحنا في Cohere
            self.logger.error("CoHere client was not set")
            return None
        # نتأكد من موديل التوليد
        if not self.generation_model_id:
            self.logger.error("Generation model for CoHere was not set")
            # ✅ تصحيح: كان ناقص return None
            return None
        # ✅ تصحيح: مفيش mutable default
        if chat_history is None:
            chat_history = []
        # الافتراضي لو مبعتش
        max_output_tokens = max_output_tokens if max_output_tokens else self.default_generation_max_output_tokens
        # is not None عشان الـ 0 يتحسب
        temperature = temperature if temperature is not None else self.default_generation_temprature
        # ✅ تصحيح: شلنا chat_history.append(prompt) لأن Cohere بتاخد السؤال الحالي في message،
        # ولو ضفناه في الـ history كمان بيتكرر مرتين
        response = self.client.chat(
            model=self.generation_model_id,
            # الرسائل السابقة بس
            chat_history=chat_history,
            # السؤال الحالي
            # ✅ تصحيح: شلنا process_text عشان كانت بتقص البرومبت (المستندات + السؤال) لأول 1024 حرف
            message=prompt,
            # ✅ تصحيح: كنا بنحسبهم ومش بنبعتهم للموديل أبدا
            max_tokens=max_output_tokens,
            temperature=temperature
        )
        # نتأكد من الرد
        if not response or not response.text:
            self.logger.error("Error while generating text with CoHere")
            return None
        # نرجع النص
        return response.text

    # تحويل نص لفيكتور
    def embed_text(self, text: str, document_type: str = None):
        # نتأكد من الكلاينت
        if not self.client:
            self.logger.error("CoHere client was not set")
            return None
        # نتأكد من موديل الـ embedding
        if not self.embedding_model_id:
            self.logger.error("Embedding model for CoHere was not set")
            return None

        # ✅ تصحيح: لازم نستخدم .value (النص) مش الـ Enum نفسه، لأن Cohere بتاخد string
        input_type = self.enums.DOCUMNET.value
        # ✅ تصحيح: NLPController بيبعت document_type كـ string (.value) فنقارن بـ .value، المقارنة القديمة مكانتش بتتحقق أبدا
        if document_type == DocumentTypeEnum.QUERY.value:
            # لو سؤال نغير النوع
            input_type = self.enums.QUERY.value
        # ننده الـ embed
        response = self.client.embed(
            model=self.embedding_model_id,
            texts=[self.process_text(text)],
            # ✅ تصحيح: كنا بنبعت document_type (ممكن يبقى None) بدل input_type
            input_type=input_type,
            embedding_types=['float']
        )
        # ⚠️ لو جالك AttributeError على .float، في بعض نسخ cohere اسمها float_ (استخدمها بدلها)
        if not response or not response.embeddings or not response.embeddings.float:
            self.logger.error("Error while embedding text with CoHere")
            return None

        # نرجع أول فيكتور (لأننا بعتنا نص واحد)
        return response.embeddings.float[0]

    # بيعمل embedding لمجموعة نصوص على دفعات (Cohere بتقبل لحد 96 نص في النداء الواحد)
    # ده بيقلل عدد النداءات جدا عشان منعديش limit الـ trial key (100 نداء في الدقيقة)
    def embed_texts(self, texts: list, document_type: str = None, batch_size: int = 96):
        if not self.client:
            self.logger.error("CoHere client was not set")
            return None
        if not self.embedding_model_id:
            self.logger.error("Embedding model for CoHere was not set")
            return None

        input_type = CoHereEnum.DOCUMNET.value
        if document_type == DocumentTypeEnum.QUERY.value:
            input_type = CoHereEnum.QUERY.value

        vectors = []
        for i in range(0, len(texts), batch_size):
            batch = [self.process_text(t) for t in texts[i:i + batch_size]]
            try:
                response = self.client.embed(
                    model=self.embedding_model_id,
                    texts=batch,
                    input_type=input_type,
                    embedding_types=['float']
                )
            # لو حصل خطأ (زي 429 TooManyRequests) نرجع None بدل ما السيرفر يطلع 500
            except Exception as e:
                self.logger.error(f"Error while batch embedding with CoHere: {e}")
                return None

            if not response or not response.embeddings or not response.embeddings.float \
                    or len(response.embeddings.float) != len(batch):
                self.logger.error("Error while batch embedding with CoHere")
                return None
            vectors.extend(response.embeddings.float)

        return vectors

    # تكوين رسالة للـ history
    def construct_prompt(self, prompt: str, role: str):
        return {
            "role": role,
            # ✅ تصحيح: في Cohere v1 مفتاح النص في chat_history اسمه "message" مش "content"
            # ✅ تصحيح: شلنا process_text عشان متقصش الـ system prompt لأول 1024 حرف
            "message": prompt
        }
