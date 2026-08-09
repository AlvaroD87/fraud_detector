import uuid
from typing import Any

from sqlalchemy import Float, ForeignKey, String
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class TransactionDetailModel(Base):
    __tablename__ = "transaction_froud_details"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True, 
        default=uuid.uuid4
    )

    user_id: Mapped[str] = mapped_column(String(50))

    froud_score: Mapped[float] = mapped_column(Float)

    froud_reasons: Mapped[list[str]] = mapped_column(
        ARRAY(String), 
        nullable=False, 
        default=list  # Default empty array []
    )

    # Optional: Relationship back to parent TransactionModel
    transactions: Mapped[list["TransactionModel"]] = relationship(
        "TransactionModel", 
        back_populates="transaction_froud_detail"
    )

class TransactionModel(Base):
    __tablename__ = "transactions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True, 
        default=uuid.uuid4
    )

    transaction: Mapped[dict[str, Any]] = mapped_column(
        JSONB, 
        nullable=False,
        default=dict  # Default empty JSON object {}
    )

    # 1. Foreign Key Column referencing transaction_details.id
    transaction_froud_detail_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("transaction_froud_details.id", ondelete="CASCADE"),
        nullable=False
    )

    # 2. Relationship object for easy ORM joins and property access
    transaction_froud_detail: Mapped["TransactionDetailModel"] = relationship(
        "TransactionDetailModel",
        back_populates="transactions"
    )