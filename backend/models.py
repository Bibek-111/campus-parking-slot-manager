from typing import Optional

from sqlalchemy import CheckConstraint, Integer, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class Slot(Base):
    __tablename__ = "slots"
    __table_args__ = (
        UniqueConstraint("vehicle_number", name="uq_slots_vehicle_number"),
        CheckConstraint(
            "status IN ('Occupied', 'Free')",
            name="ck_slots_status",
        ),
        {"sqlite_autoincrement": True},
    )

    slot_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )
    vehicle_number: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    owner_name: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    slot_zone: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False)