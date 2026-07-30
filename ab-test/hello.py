from fastapi import FastAPI, Header, HTTPException
from typing import Annotated
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_session
from contextlib import asynccontextmanager
from config import EXPERIMENTS
from database import setup_db
from models import DevicesOrm, AssignmentsOrm
from services import device_service
from cache import get_cached_assignment, set_cached_assignment

DBDep = Annotated[AsyncSession, Depends(get_session)]

@asynccontextmanager
async def lifespan(app: FastAPI):
    await setup_db()
    yield

app = FastAPI(lifespan=lifespan)

@app.get("/experiments")
async def get_experiments(
    db: DBDep,
    device_token: str = Header(..., description="Уникальное значение ID устройства")
):
    cached_result = {}
    for exp_key in EXPERIMENTS.keys():
        cached = await get_cached_assignment(device_token=device_token, experiment_key=exp_key)
        if cached:
            cached_result[exp_key] = cached

    if len(cached_result) == len(EXPERIMENTS):
        return cached_result

    device = await device_service.get_or_create_device(db=db, device_token=device_token)
    result = {}

    for exp_key, exp_config in EXPERIMENTS.items():
        cached = await get_cached_assignment(device_token=device_token, experiment_key=exp_key)
        if cached:
            result[exp_key] = cached
            continue

        assignment = await device_service.get_assigment(
            db=db,
            device_id=device.id,
            experiment_key=exp_key
        )

        if assignment:
            result[exp_key] = assignment.option_value
            await set_cached_assignment(device_token=device_token, experiment_key=exp_key, value=assignment.option_value)
            continue

        if device_service.is_device_eligible(
            device_first_seen=device.first_seen,
            experiment_created_at=exp_config["created_at"]
        ):
            option = await device_service.get_option(
                db=db,
                device_id=device.id,
                experiment_key=exp_key,
                options=exp_config["options"]
            )
            result[exp_key] = option
            await set_cached_assignment(device_token=device_token, experiment_key=exp_key, value=option.option_value)

    await db.commit()
    return result
