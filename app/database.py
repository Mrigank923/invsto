"""Database connection and initialization."""
import os
from prisma import Prisma
from typing import Optional

# Global Prisma client instance
db: Optional[Prisma] = None


async def init_db():
    """Initialize database connection."""
    global db
    db = Prisma()
    await db.connect()


async def close_db():
    """Close database connection."""
    global db
    if db:
        await db.disconnect()


def get_db() -> Prisma:
    """Get Prisma client instance."""
    global db
    if db is None:
        raise RuntimeError("Database not initialized")
    return db
