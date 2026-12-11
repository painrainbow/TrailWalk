"""Add email accounts and revocable tokens."""
from alembic import op
import sqlalchemy as sa
revision = 'a9204fauth01'
down_revision = 'b150f91c4db7'
branch_labels = None
depends_on = None

def upgrade():
    op.add_column('users', sa.Column('email', sa.String(254), nullable=True))
    op.add_column('users', sa.Column('password_hash', sa.String(255), nullable=True))
    op.add_column('users', sa.Column('token_hash', sa.String(64), nullable=True))
    op.add_column('users', sa.Column('token_expires', sa.DateTime(timezone=True), nullable=True))
    op.create_unique_constraint('uq_users_email', 'users', ['email'])
    op.create_unique_constraint('uq_users_token_hash', 'users', ['token_hash'])

def downgrade():
    op.drop_constraint('uq_users_token_hash', 'users', type_='unique')
    op.drop_constraint('uq_users_email', 'users', type_='unique')
    for col in ('token_expires', 'token_hash', 'password_hash', 'email'):
        op.drop_column('users', col)
