"""add chunk text and order, relax chunk name, widen asset name

Revision ID: a41c7d9e2b60
Revises: e33223b051d8
Create Date: 2026-12-25 19:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a41c7d9e2b60'
down_revision: Union[str, None] = 'e33223b051d8'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ✅ إضافة: عمود chunk_text لأنه موجود في الـ model ومكانش في الجدول، فأي insert كان هيفشل
    op.add_column('data_chunks', sa.Column('chunk_text', sa.Text(), nullable=False))
    # ✅ إضافة: عمود chunk_order لنفس السبب
    op.add_column('data_chunks', sa.Column('chunk_order', sa.Integer(), nullable=False))
    # ✅ تصحيح: name بقى اختياري لأن الكود مش بيبعته، والجدول كان بيرفض NULL
    op.alter_column('data_chunks', 'name', existing_type=sa.String(), nullable=True)
    # ✅ تصحيح: asset_name بقى 255 لأن أسماء الملفات ممكن تعدي 100 حرف
    op.alter_column('assets', 'asset_name',
                    existing_type=sa.String(length=100),
                    type_=sa.String(length=255),
                    existing_nullable=False)


def downgrade() -> None:
    # ⚠️ الرجوع هيفشل لو فيه أسماء أطول من 100 حرف أو chunks من غير name، وده أحسن من إن الداتا تتقص في السر
    op.alter_column('assets', 'asset_name',
                    existing_type=sa.String(length=255),
                    type_=sa.String(length=100),
                    existing_nullable=False)
    op.alter_column('data_chunks', 'name', existing_type=sa.String(), nullable=False)
    op.drop_column('data_chunks', 'chunk_order')
    op.drop_column('data_chunks', 'chunk_text')
