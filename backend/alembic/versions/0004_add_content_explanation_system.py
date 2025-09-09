"""Add content explanation system

Revision ID: 0004
Revises: 0003
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0004'
down_revision = '0003'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create explanation type enum
    op.execute("CREATE TYPE explanationtype AS ENUM ('feynman', 'analogy', 'step_by_step', 'visual', 'comparison')")
    
    # Create complexity level enum
    op.execute("CREATE TYPE complexitylevel AS ENUM ('beginner', 'intermediate', 'advanced', 'expert')")
    
    # Create explanation status enum
    op.execute("CREATE TYPE explanationstatus AS ENUM ('pending', 'generating', 'completed', 'failed')")
    
    # Create content_explanations table
    op.create_table('content_explanations',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('document_id', sa.Integer(), nullable=True),
    sa.Column('source_content', sa.Text(), nullable=False),
    sa.Column('explanation_type', sa.Enum('FEYNMAN', 'ANALOGY', 'STEP_BY_STEP', 'VISUAL', 'COMPARISON', name='explanationtype'), nullable=False),
    sa.Column('complexity_level', sa.Enum('BEGINNER', 'INTERMEDIATE', 'ADVANCED', 'EXPERT', name='complexitylevel'), nullable=False),
    sa.Column('simplified_explanation', sa.Text(), nullable=False),
    sa.Column('key_concepts', sa.JSON(), nullable=True),
    sa.Column('analogies', sa.JSON(), nullable=True),
    sa.Column('step_by_step_breakdown', sa.JSON(), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
    sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
    sa.Column('status', sa.Enum('PENDING', 'GENERATING', 'COMPLETED', 'FAILED', name='explanationstatus'), nullable=True),
    sa.Column('generation_model', sa.String(length=100), nullable=True),
    sa.Column('generation_time', sa.Float(), nullable=True),
    sa.Column('readability_score', sa.Float(), nullable=True),
    sa.Column('complexity_reduction', sa.Float(), nullable=True),
    sa.Column('user_rating', sa.Float(), nullable=True),
    sa.Column('usage_count', sa.Integer(), nullable=True),
    sa.ForeignKeyConstraint(['document_id'], ['documents.id'], ),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_content_explanations_id'), 'content_explanations', ['id'], unique=False)
    op.create_index(op.f('ix_content_explanations_user_id'), 'content_explanations', ['user_id'], unique=False)
    op.create_index(op.f('ix_content_explanations_document_id'), 'content_explanations', ['document_id'], unique=False)
    
    # Create learning_paths table
    op.create_table('learning_paths',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('explanation_id', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('path_name', sa.String(length=255), nullable=False),
    sa.Column('path_description', sa.Text(), nullable=True),
    sa.Column('steps', sa.JSON(), nullable=False),
    sa.Column('prerequisites', sa.JSON(), nullable=True),
    sa.Column('learning_objectives', sa.JSON(), nullable=True),
    sa.Column('current_step', sa.Integer(), nullable=True),
    sa.Column('completed_steps', sa.JSON(), nullable=True),
    sa.Column('progress_percentage', sa.Float(), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
    sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
    sa.Column('is_active', sa.Boolean(), nullable=True),
    sa.Column('estimated_duration', sa.Integer(), nullable=True),
    sa.ForeignKeyConstraint(['explanation_id'], ['content_explanations.id'], ),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_learning_paths_id'), 'learning_paths', ['id'], unique=False)
    op.create_index(op.f('ix_learning_paths_explanation_id'), 'learning_paths', ['explanation_id'], unique=False)
    op.create_index(op.f('ix_learning_paths_user_id'), 'learning_paths', ['user_id'], unique=False)
    
    # Create explanation_feedback table
    op.create_table('explanation_feedback',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('explanation_id', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('rating', sa.Integer(), nullable=False),
    sa.Column('helpfulness_score', sa.Integer(), nullable=True),
    sa.Column('clarity_score', sa.Integer(), nullable=True),
    sa.Column('feedback_text', sa.Text(), nullable=True),
    sa.Column('was_too_simple', sa.Boolean(), nullable=True),
    sa.Column('was_too_complex', sa.Boolean(), nullable=True),
    sa.Column('needed_more_examples', sa.Boolean(), nullable=True),
    sa.Column('needed_more_analogies', sa.Boolean(), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
    sa.ForeignKeyConstraint(['explanation_id'], ['content_explanations.id'], ),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_explanation_feedback_id'), 'explanation_feedback', ['id'], unique=False)
    op.create_index(op.f('ix_explanation_feedback_explanation_id'), 'explanation_feedback', ['explanation_id'], unique=False)
    op.create_index(op.f('ix_explanation_feedback_user_id'), 'explanation_feedback', ['user_id'], unique=False)


def downgrade() -> None:
    # Drop tables
    op.drop_index(op.f('ix_explanation_feedback_user_id'), table_name='explanation_feedback')
    op.drop_index(op.f('ix_explanation_feedback_explanation_id'), table_name='explanation_feedback')
    op.drop_index(op.f('ix_explanation_feedback_id'), table_name='explanation_feedback')
    op.drop_table('explanation_feedback')
    
    op.drop_index(op.f('ix_learning_paths_user_id'), table_name='learning_paths')
    op.drop_index(op.f('ix_learning_paths_explanation_id'), table_name='learning_paths')
    op.drop_index(op.f('ix_learning_paths_id'), table_name='learning_paths')
    op.drop_table('learning_paths')
    
    op.drop_index(op.f('ix_content_explanations_document_id'), table_name='content_explanations')
    op.drop_index(op.f('ix_content_explanations_user_id'), table_name='content_explanations')
    op.drop_index(op.f('ix_content_explanations_id'), table_name='content_explanations')
    op.drop_table('content_explanations')
    
    # Drop enums
    op.execute('DROP TYPE IF EXISTS explanationstatus')
    op.execute('DROP TYPE IF EXISTS complexitylevel')
    op.execute('DROP TYPE IF EXISTS explanationtype')
