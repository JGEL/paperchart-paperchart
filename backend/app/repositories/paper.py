import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.paper import Paper


class PaperRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, paper_id: uuid.UUID) -> Paper | None:
        return self.session.get(Paper, paper_id)

    def get_by_sha256(self, sha256: str) -> Paper | None:
        return self.session.scalar(select(Paper).where(Paper.sha256 == sha256))

    def add(self, paper: Paper) -> Paper:
        self.session.add(paper)
        self.session.commit()
        self.session.refresh(paper)
        return paper
