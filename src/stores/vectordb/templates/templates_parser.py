import os

class TemplatesParser:
    def __init__(self,language:str=None,Default_language="en"):
        self.current_path=os.path.dirname(os.path.abspath(__file__))
        self.Deafault_language=Default_language
        # ✅ تصحيح: كانت set_language(...) من غير self، وده كان بيدي NameError والسيرفر مش بيقوم
        self.language=self.set_language(language=language)



    # ✅ تصحيح: الدالة دي كانت مزاحة (indent) جوه __init__ فمكانتش method في الكلاس، رجعناها لمستوى الكلاس
    def set_language(self,language:str):
        if not language:
            self.language=self.Deafault_language
            return self.language
        language_path=os.path.join(self.current_path,"locales",language)
        if os.path.exists(language_path):
            self.language=language
            return self.language
        else:
            self.language=self.Deafault_language
            return self.language

    # ✅ تصحيح: نفس المشكلة، كانت جوه __init__ فـ templates_parser.get(...) كانت بتدي AttributeError
    # ✅ تصحيح: vars:dict={} خطر (mutable default بيتشارك بين النداءات)، خليناها None
    def get(self,group:str,key:str,vars:dict=None):
        if vars is None:
            vars={}
        if not group or not key:
            return None

        group_path=os.path.join(self.current_path,"locales",self.language,group+".py")
        targeted_language=self.language
        if not os.path.exists(group_path):
            group_path=os.path.join(self.current_path,"locales",self.Deafault_language,group+".py")
            targeted_language=self.Deafault_language

        if not os.path.exists(group_path):
            return None

        module=__import__(f"stores.vectordb.templates.locales.{targeted_language}.{group}",fromlist=[group])

        if not module:
            return None

        # ✅ تصحيح: getattr من غير default بيضرب AttributeError لو الـ key مش موجود، دلوقتي بيرجع None
        key_attribute=getattr(module,key,None)
        if key_attribute is None:
            return None
        return    key_attribute.substitute(vars)
