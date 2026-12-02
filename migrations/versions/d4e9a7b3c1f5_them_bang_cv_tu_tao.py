"""them bang cv_documents cho chuc nang Tao CV

Revision ID: d4e9a7b3c1f5
Revises: c3d8f1a2b6e4
Create Date: 2026-12-02 18:30:00

"""
from alembic import op
import sqlalchemy as sa


revision = 'd4e9a7b3c1f5'
down_revision = 'c3d8f1a2b6e4'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'cv_documents',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=120), nullable=False),
        sa.Column('template', sa.String(length=20), nullable=False),
        sa.Column('color', sa.String(length=20), nullable=False),
        sa.Column('data', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    with op.batch_alter_table('cv_documents', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_cv_documents_user_id'), ['user_id'], unique=False)


def downgrade():
    with op.batch_alter_table('cv_documents', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_cv_documents_user_id'))
    op.drop_table('cv_documents')
