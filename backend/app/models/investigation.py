import uuid

from sqlalchemy import Column, DateTime, String, JSON, Text
from sqlalchemy.sql import func

from app.core.database import Base


class Investigation(Base):
    __tablename__ = "investigations"

    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    request = Column(Text, nullable=False)
    task_type = Column(String(100), nullable=False)

    plan = Column(JSON, nullable=False)
    analysis = Column(JSON, nullable=False)
    validation = Column(JSON, nullable=False)

    report = Column(Text, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
