# enum أسماء الـ providers
from .LLMEnums import LLmEnum
# الـ providers نفسها
from .providers import OpenAIProvider, CoHereProvider


# المصنع اللي بيعمل الـ LLM provider حسب الإعدادات
class LLMProviderFactory:
    # ✅ تصحيح بسيط: config مش dict، هو object الـ Settings (بنقرا منه attributes)
    def __init__(self, config):
        # نخزن الإعدادات
        self.config = config

    # بيرجع provider حسب الاسم
    def create(self, provider: str):
        # لو OpenAI
        if provider == LLmEnum.OPENAI.value:
            return OpenAIProvider(
                # مفتاح الـ API
                api_key=self.config.OPENAI_API_KEY,
                # الـ base url (ممكن تستخدمه لأي سيرفر متوافق مع OpenAI)
                base_url=self.config.OPENAI_BASE_URL,
                # أقصى عدد tokens في الرد
                default_generation_max_output_tokens=self.config.GENERATION_DEFAULT_MAX_TOKENS,
                # الـ temperature الافتراضية
                default_generation_temprature=self.config.GENERATION_DEFAULT_TEMPRATURE,
                # أقصى عدد حروف للمدخل
                default_input_max_characters=self.config.INPUT_DEFAULT_MAX_CHARACTERS
            )
        # لو Cohere
        if provider == LLmEnum.COHERE.value:
            return CoHereProvider(
                # ⚠️ اتأكد إن الاسم CHOHERE_API_KEY مكتوب بنفس الشكل في helpers/config.py و .env (شكله typo)
                api_key=self.config.CHOHERE_API_KEY,
                default_generation_max_output_tokens=self.config.GENERATION_DEFAULT_MAX_TOKENS,
                default_generation_temprature=self.config.GENERATION_DEFAULT_TEMPRATURE,
                default_input_max_characters=self.config.INPUT_DEFAULT_MAX_CHARACTERS
            )
        # ✅ تصحيح: نوضح الخطأ بدل ما نرجع None
        raise ValueError(f"Unsupported LLM provider: {provider}")
