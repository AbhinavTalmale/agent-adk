"""
Database setup — async SQLAlchemy engine + session factory.
In TS terms: this is like creating a Prisma client or TypeORM DataSource.
"""

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from config import settings

# Engine = the connection pool to Postgres
# (like new Pool() in node-postgres)
engine = create_async_engine(
    settings.database_url,
    echo=False,  # Set True to see SQL queries in console (noisy but useful for debugging)
)

# Session factory — creates a new DB session per request
# (like a transaction scope in TypeORM)
async_session = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,  # Don't invalidate objects after commit
)


async def get_db():
    """
    FastAPI dependency that provides a DB session per request.
    In Express terms: this is middleware that attaches `req.db`.

    Usage in a route:
        async def my_route(db: AsyncSession = Depends(get_db)):
            ...
    """
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
