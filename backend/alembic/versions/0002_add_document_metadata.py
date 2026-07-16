"""Add optional document metadata fields."""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "papers",
        sa.Column("document_type", sa.String(length=32), nullable=False, server_default="unknown"),
    )
    op.add_column("papers", sa.Column("page_count", sa.Integer(), nullable=True))
    op.add_column("papers", sa.Column("title", sa.String(length=1000), nullable=True))
    op.add_column("papers", sa.Column("authors", sa.JSON(), nullable=False, server_default="[]"))
    op.add_column("papers", sa.Column("doi", sa.String(length=255), nullable=True))
    op.add_column("papers", sa.Column("journal", sa.String(length=500), nullable=True))
    op.add_column("papers", sa.Column("publication_year", sa.Integer(), nullable=True))
    op.add_column("papers", sa.Column("abstract", sa.Text(), nullable=True))
    op.add_column("papers", sa.Column("language", sa.String(length=32), nullable=True))
    op.add_column("papers", sa.Column("version_label", sa.String(length=255), nullable=True))
    op.add_column(
        "papers",
        sa.Column(
            "metadata_status", sa.String(length=32), nullable=False, server_default="missing"
        ),
    )
    op.add_column(
        "papers", sa.Column("metadata_sources", sa.JSON(), nullable=False, server_default="{}")
    )
    op.add_column(
        "papers", sa.Column("metadata_confidence", sa.JSON(), nullable=False, server_default="{}")
    )


def downgrade() -> None:
    for column in (
        "metadata_confidence",
        "metadata_sources",
        "metadata_status",
        "version_label",
        "language",
        "abstract",
        "publication_year",
        "journal",
        "doi",
        "authors",
        "title",
        "page_count",
        "document_type",
    ):
        op.drop_column("papers", column)
