import random
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from models import DevicesOrm, AssignmentsOrm, LogsOrm
from sqlalchemy.dialects.postgresql import insert

async def log_event(
    db: AsyncSession,
    device_id: int | None,
    experiment_key: str | None,
    event_type: str,
    message: str,
    extra_data: dict | None = None
):
    log = LogsOrm(
        device_id=device_id,
        experiment_key=experiment_key,
        event_type=event_type,
        message=message,
        extra_data=extra_data
    )
    db.add(log)

def choose_option(*, options: dict) -> str:
    option_keys = list(options.keys())
    option_value = list(options.values())
    return random.choices(option_keys, weights=option_value, k=1)[0]

class DeviceService:

    async def get_or_create_device(self, *, db: AsyncSession, device_token: str) -> DevicesOrm:
        insert_stmt = insert(DevicesOrm).values(device_token=device_token)
        stmt = insert_stmt.on_conflict_do_update(
            index_elements=[DevicesOrm.device_token],
            set_={"device_token": insert_stmt.excluded.device_token},
        ).returning(DevicesOrm)
        result = await db.execute(stmt)
        device = result.scalar_one()
        return device

    async def get_assigment(self, *, db: AsyncSession, device_id: int, experiment_key: str) -> AssignmentsOrm:
        stmt = select(AssignmentsOrm).where(
            AssignmentsOrm.device_id == device_id,
            AssignmentsOrm.experiment_key == experiment_key
        )
        result = await db.execute(stmt)
        device_experiment = result.scalar_one_or_none()
        return device_experiment

    async def get_option(self, *, db: AsyncSession, device_id: int, experiment_key: str, options: dict) -> AssignmentsOrm:
        option = choose_option(options=options)
        insert_assigment = insert(AssignmentsOrm).values(
            device_id=device_id,
            experiment_key=experiment_key,
            option_value = option)
        stmt = insert_assigment.on_conflict_do_update(
            index_elements=[AssignmentsOrm.device_id, AssignmentsOrm.experiment_key],
            set_={"option_value": insert_assigment.excluded.option_value}
        ).returning(AssignmentsOrm)
        result = await db.execute(stmt)
        device_option = result.scalar_one()
        await log_event(db, device_id, experiment_key, "assignment", f"Назначена опция {option}")
        return device_option

    async def is_device_eligible(self, *, device_first_seen: datetime, experiment_created_at: datetime):
        return device_first_seen >= experiment_created_at


device_service = DeviceService()
