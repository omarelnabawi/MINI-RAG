import uuid

from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Index, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

from .minirag_base import SQLAlchemyBase


class Asset(SQLAlchemyBase):
    __tablename__ = "assets"

    # رقم الملف الأساسي
    asset_id = Column(Integer, primary_key=True, autoincrement=True)
    # معرّف فريد بيتعمل لوحده
    asset_uuid = Column(UUID(as_uuid=True), default=uuid.uuid4, unique=True, nullable=False)
    # المشروع اللي الملف تبعه
    asset_project_id = Column(Integer, ForeignKey("projects.project_id"), nullable=False)

    # نوع الملف
    asset_type = Column(String(100), nullable=False)
    # اسم الملف
    # ✅ تصحيح: 255 بدل 100 لأن الاسم بيتزود عليه 13 حرف، فالأسماء الطويلة كانت هتفشل بعد حفظ الملف على الهارد
    asset_name = Column(String(255), nullable=False)
    # حجم الملف
    asset_size = Column(Integer, nullable=True)
    # إعدادات إضافية بصيغة JSON
    asset_config = Column(JSONB, nullable=True)
    # وقت الرفع كنص (مش datetime)
    asset_pushed_at = Column(String, nullable=True)

    # وقت الإضافة، الداتابيز بتحطه لوحدها
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    # default للإضافة، و onupdate للتعديل
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now(), nullable=False)

    # الاسم هنا لازم يطابق assets في Project
    project = relationship("Project", back_populates="assets")
    # كل الـ chunks بتاعة الملف، وبتتمسح معاه
    data_chunks = relationship("DataChunk", back_populates="asset", cascade="all, delete-orphan")

    __table_args__ = (
        # فهارس لتسريع البحث بالمشروع وبالنوع
        Index("ix_asset_project_id", "asset_project_id"),
        Index("ix_asset_type", "asset_type"),
    )