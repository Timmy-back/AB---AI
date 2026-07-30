from datetime import datetime
from sqlalchemy import ForeignKey, JSON, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from database import Base


class DevicesOrm(Base):
    __tablename__ = "devices"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    device_token: Mapped[str] = mapped_column(unique=True, index=True)
    first_seen: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)


class AssignmentsOrm(Base):
    __tablename__ = "assignments"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    device_id: Mapped[int] = mapped_column(ForeignKey("devices.id"), index=True)
    experiment_key: Mapped[str] = mapped_column(index=True)
    option_value: Mapped[str]
    assigned_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    __table_args__ = (
            UniqueConstraint('device_id', 'experiment_key', name='uq_device_experiment'),
        )

class LogsOrm(Base):
    __tablename__ = "logs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    device_id: Mapped[int] = mapped_column(ForeignKey("devices.id"), nullable=True, index=True)
    experiment_key: Mapped[str] = mapped_column(index=True)
    event_type: Mapped[str] = mapped_column(index=True)  # request, assignment, error
    message: Mapped[str]
    extra_data: Mapped[dict] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
