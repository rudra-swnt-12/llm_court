from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.investigations.models import structured


class Publication(Base):
    __tablename__ = "court_publications"

    case_id: Mapped[str] = mapped_column(ForeignKey("investigations.id", ondelete="CASCADE"), primary_key=True)
    published_at: Mapped[int] = mapped_column(index=True)
    snapshot: Mapped[dict] = mapped_column(structured)
