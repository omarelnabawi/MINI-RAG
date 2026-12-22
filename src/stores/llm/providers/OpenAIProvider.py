# الـ interface
from ..LLMinterface import LLMinterface
# roles بتاعة OpenAI
from ..LLMEnums import OpenAIEnum
# كلاينت OpenAI
from openai import OpenAI
# اللوج
import logging


# provider بتاع OpenAI
class OpenAIProvider(LLMinterface):
    # الكونستركتور
    def __init__(self, api_key: str, base_url: str = None,
                 default_input_max_characters: int = 1000,
                 default_generation_max_output_tokens: int = 1000,
                 default_generation_temprature: float = .1):
        # مفتاح الـ API
        self.api_key = api_key
        # الـ base url
        self.base_url = base_url

        # أقصى حروف للمدخل
        self.default_input_max_characters = default_input_max_characters
        # أقصى tokens للمخرج
        self.default_generation_max_output_tokens = default_generation_max_output_tokens
        # temperature الافتراضية
        self.default_generation_temprature = default_generation_temprature

        # موديل التوليد (هيتحدد من main)
        self.generation_model_id = None

        # موديل الـ embedding وحجمه
        self.embedding_model_id = None
        self.embedding_model_size = None

        # نعمل الكلاينت
        self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)

        self.enums=OpenAIEnum
        # اللوجر
        self.logger = logging.getLogger(__name__)

    # بنقص النص لأول N حرف ونشيل المسافات من الأطراف
    def process_text(self, text: str):
        return text[:self.default_input_max_characters].strip()

    # تحديد موديل التوليد
    def set_generation_model(self, model_id: str):
        self.generation_model_id = model_id

    # ✅ تصحيح: embedding_size: int (كانت =int)
    def set_embedding_model(self, model_id: str, embedding_size: int):
        # اسم موديل الـ embedding
        self.embedding_model_id = model_id
        # حجم الفيكتور (لازم يطابق الموديل، وبيروح للـ collection)
        self.embedding_model_size = embedding_size

    # توليد نص
    def generate_text(self, prompt: str, role: str, max_output_tokens: int = None,
                      temperature: float = None,
                      chat_history: list = None):
        # نتأكد إن الكلاينت موجود
        if not self.client:
            self.logger.error("OpenAI client was not set")
            return None
        # نتأكد إن موديل التوليد متحدد
        if not self.generation_model_id:
            self.logger.error("Generation model for OpenAI was not set")
            # ✅ تصحيح: كان ناقص return None فالكود كان بيكمل بموديل None
            return None
        # ✅ تصحيح: لو مفيش history نعمل list جديدة (بدل الـ mutable default)
        if chat_history is None:
            chat_history = []
        # لو مبعتش max tokens نستخدم الافتراضي
        max_output_tokens = max_output_tokens if max_output_tokens else self.default_generation_max_output_tokens
        # ✅ تصحيح: is not None عشان لو بعت temperature=0 ميتعاملش كأنه فاضي
        temperature = temperature if temperature is not None else self.default_generation_temprature
        # نضيف سؤال المستخدم لتاريخ الشات
        chat_history.append(self.construct_prompt(prompt=prompt,
                                                  role=self.enums.USER.value))
        # ننده الموديل
        response = self.client.chat.completions.create(
            model=self.generation_model_id,
            # ✅ تصحيح (خطأ أساسي): الباراميتر اسمه messages مش message
            messages=chat_history,
            max_tokens=max_output_tokens,
            temperature=temperature
        )
        # نتأكد إن الرد سليم
        if not response or not response.choices or len(response.choices) == 0 or not response.choices[0].message:
            self.logger.error("Error while generating text with OpenAI")
            return None
        # ✅ تصحيح: message ده object مش dict، فنستخدم .content مش ["content"]
        return response.choices[0].message.content

    # تحويل نص لفيكتور
    def embed_text(self, text: str, document_type: str = None):
        # نتأكد من الكلاينت
        if not self.client:
            self.logger.error("OpenAI client was not set")
            return None
        # نتأكد من موديل الـ embedding
        if not self.embedding_model_id:
            self.logger.error("Embedding model for OpenAI was not set")
            return None
        # ننده الـ embeddings API
        response = self.client.embeddings.create(
            model=self.embedding_model_id,
            # ✅ تصحيح: نقص النص زي Cohere عشان الاتنين يتصرفوا نفس التصرف
            input=self.process_text(text)
        )
        # ✅ تصحيح (خطأ أساسي): مفيش attribute اسمه choice، الصح embedding
        if not response or not response.data or len(response.data) == 0 or not response.data[0].embedding:
            self.logger.error("Error while embedding text with OpenAI")
            return None

        # ✅ تصحيح (خطأ أساسي): لازم نرجع الفيكتور (list of floats) مش الـ response كله، لأن Qdrant مستنى list
        return response.data[0].embedding

    # بيعمل embedding لمجموعة نصوص على دفعات (OpenAI بتقبل list في input)
    def embed_texts(self, texts: list, document_type: str = None, batch_size: int = 100):
        if not self.client:
            self.logger.error("OpenAI client was not set")
            return None
        if not self.embedding_model_id:
            self.logger.error("Embedding model for OpenAI was not set")
            return None

        vectors = []
        for i in range(0, len(texts), batch_size):
            batch = [self.process_text(t) for t in texts[i:i + batch_size]]
            try:
                response = self.client.embeddings.create(
                    model=self.embedding_model_id,
                    input=batch
                )
            except Exception as e:
                self.logger.error(f"Error while batch embedding with OpenAI: {e}")
                return None

            if not response or not response.data or len(response.data) != len(batch):
                self.logger.error("Error while batch embedding with OpenAI")
                return None
            # نرتب حسب index عشان الفيكتورز تفضل بنفس ترتيب النصوص
            vectors.extend(d.embedding for d in sorted(response.data, key=lambda d: d.index))

        return vectors

    # بتكوّن رسالة بالشكل اللي OpenAI عايزاه
    def construct_prompt(self, prompt: str, role: str):
        return {
            "role": role,
            # ✅ تصحيح: process_text كانت بتقص البرومبت لأول INPUT_DEFAULT_MAX_CHARACTERS (1024 حرف)،
            # فالمستندات والسؤال كانوا بيتقطعوا. القص فاضل في الـ embedding بس
            "content": prompt
        }
