import random
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_

from models import AssignmentsOrm, LogsOrm
from config import EXPERIMENTS


class AIAnalyzer:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_statistics(self, *, experiment_key: str) -> dict:
        stmt = select(
            AssignmentsOrm.option_value,
            func.count(AssignmentsOrm.id).label("count")
        ).where(
            AssignmentsOrm.experiment_key == experiment_key
        ).group_by(AssignmentsOrm.option_value)

        result = await self.db.execute(stmt)
        rows = result.all()

        return {row.option_value: row.count for row in rows}
