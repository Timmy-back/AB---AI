from sqlalchemy.orm import declarative_base
from sqlalchemy.ext.asyncio import  create_async_engine, async_sessionmaker


engine = create_async_engine("postgresql+asyncpg://postgres:postgres@localhost:5432/ABtest")
new_session = async_sessionmaker(bind=engine, expire_on_commit=False)
Base = declarative_base()

async def get_session():
    async with new_session() as sess:
        yield sess


async def setup_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
