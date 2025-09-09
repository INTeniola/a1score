"""Add AI quiz generation system

Revision ID: 0003
Revises: 0002
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0003'
down_revision = '0002'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Update difficulty level enum
    op.execute("ALTER TYPE difficultylevel RENAME TO difficultylevel_old")
    op.execute("CREATE TYPE difficultylevel AS ENUM ('beginner', 'intermediate', 'advanced')")
    op.execute("ALTER TABLE quizzes ALTER COLUMN difficulty_level TYPE difficultylevel USING difficulty_level::text::difficultylevel")
    op.execute("DROP TYPE difficultylevel_old")
    
    # Add new columns to quizzes table
    op.add_column('quizzes', sa.Column('is_ai_generated', sa.Boolean(), nullable=True, default=False))
    op.add_column('quizzes', sa.Column('generation_status', sa.Enum('PENDING', 'GENERATING', 'COMPLETED', 'FAILED', name='quizgenerationstatus'), nullable=True))
    op.add_column('quizzes', sa.Column('generation_model', sa.String(length=100), nullable=True))
    op.add_column('quizzes', sa.Column('generation_prompt', sa.Text(), nullable=True))
    op.add_column('quizzes', sa.Column('generation_metadata', sa.JSON(), nullable=True))
    op.add_column('quizzes', sa.Column('quality_score', sa.Float(), nullable=True))
    op.add_column('quizzes', sa.Column('generation_time', sa.Float(), nullable=True))
    
    # Set default values for existing records
    op.execute("UPDATE quizzes SET is_ai_generated = false WHERE is_ai_generated IS NULL")
    op.execute("UPDATE quizzes SET generation_status = 'COMPLETED' WHERE generation_status IS NULL")
    
    # Make columns non-nullable after setting defaults
    op.alter_column('quizzes', 'is_ai_generated', nullable=False)
    op.alter_column('quizzes', 'generation_status', nullable=False)


def downgrade() -> None:
    # Remove new columns
    op.drop_column('quizzes', 'generation_time')
    op.drop_column('quizzes', 'quality_score')
    op.drop_column('quizzes', 'generation_metadata')
    op.drop_column('quizzes', 'generation_prompt')
    op.drop_column('quizzes', 'generation_model')
    op.drop_column('quizzes', 'generation_status')
    op.drop_column('quizzes', 'is_ai_generated')
    
    # Revert difficulty level enum
    op.execute("ALTER TYPE difficultylevel RENAME TO difficultylevel_old")
    op.execute("CREATE TYPE difficultylevel AS ENUM ('EASY', 'MEDIUM', 'HARD', 'EXPERT')")
    op.execute("ALTER TABLE quizzes ALTER COLUMN difficulty_level TYPE difficultylevel USING difficulty_level::text::difficultylevel")
    op.execute("DROP TYPE difficultylevel_old")
    
    # Drop the new enum type
    op.execute('DROP TYPE IF EXISTS quizgenerationstatus')
