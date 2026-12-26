import uuid

from pydantic import BaseModel
from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Index, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

from .minirag_base import SQLAlchemyBase


class DataChunk(SQLAlchemyBase):
    __tablename__ = "data_chunks"

    # رقم الـ chunk الأساسي
    chunk_id = Column(Integer, primary_key=True, autoincrement=True)
    # معرّف فريد بيتعمل لوحده
    chunk_uuid = Column(UUID(as_uuid=True), default=uuid.uuid4, unique=True, nullable=False)

    # النص نفسه (جديد)
    chunk_text = Column(Text, nullable=False)
    # ترتيب الـ chunk جوه الملف (جديد)
    chunk_order = Column(Integer, nullable=False)
    # بيانات إضافية زي رقم الصفحة
    chunk_metadata = Column(JSONB, nullable=True)

    # المشروع اللي الـ chunk تبعه
    chunk_project_id = Column(Integer, ForeignKey("projects.project_id"), nullable=False)
    # الملف اللي الـ chunk طالع منه
    chunk_asset_id = Column(Integer, ForeignKey("assets.asset_id"), nullable=False)

    # الاسم والوصف بقوا اختياريين
    name = Column(String, nullable=True)
    description = Column(String)

    # وقت الإضافة، الداتابيز بتحطه لوحدها
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    # default للإضافة، و onupdate للتعديل
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now(), nullable=False)

    # الاسم هنا لازم يطابق data_chunks في Project
    project = relationship("Project", back_populates="data_chunks")
    # الاسم هنا لازم يطابق data_chunks في Asset
    asset = relationship("Asset", back_populates="data_chunks")

    __table_args__ = (
        # فهارس لتسريع البحث بالمشروع وبالملف
        Index("ix_data_chunks_project_id", "chunk_project_id"),
        Index("ix_data_chunks_asset_id", "chunk_asset_id"),
    )


# شكل النتيجة اللي بترجع من البحث، مش جدول
class RetreivalDocument(BaseModel):
    text: str
    score: float