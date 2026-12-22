# مفيش أخطاء في الملف ده
# BaseModel لعمل الـ schema
from pydantic import BaseModel
# Optional للقيم الاختيارية
from typing import Optional


# شكل الـ body بتاع push
class PushRequest(BaseModel):
    # 1 يعني امسح الـ collection القديمة، 0 يعني لأ
    do_reset: Optional[int] = 0

class SearchRequest(BaseModel):
    text:str
    limit:Optional[int]=5