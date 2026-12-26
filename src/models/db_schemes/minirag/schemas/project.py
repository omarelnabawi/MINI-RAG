import uuid

from sqlalchemy import Column, Integer, String, DateTime, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from .minirag_base import SQLAlchemyBase


class Project(SQLAlchemyBase):
    __tablename__ = "projects"

    # رقم المشروع الأساسي
    project_id = Column(Integer, primary_key=True, autoincrement=True)
    # معرّف فريد بيتعمل لوحده
    project_uuid = Column(UUID(as_uuid=True), default=uuid.uuid4, unique=True, nullable=False)
    # اسم المشروع (اختياري)
    name = Column(String, unique=True, index=True)
    # وصف المشروع (اختياري)
    description = Column(String)

    # وقت الإضافة، الداتابيز بتحطه لوحدها
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    # default للإضافة، و onupdate للتعديل
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now(), nullable=False)

    # كل الملفات بتاعة المشروع، وبتتمسح معاه
    assets = relationship("Asset", back_populates="project", cascade="all, delete-orphan")
    # كل الـ chunks بتاعة المشروع، وبتتمسح معاه
    data_chunks = relationship("DataChunk", back_populates="project", cascade="all, delete-orphan")