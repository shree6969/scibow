from motor.motor_asyncio import AsyncIOMotorClient
from typing import Optional
import os

_client: Optional[AsyncIOMotorClient] = None
_db = None


def get_database_url():
    """Get database URL from environment or use default"""
    db_host = os.getenv('DB_HOST', 'localhost')
    db_port = os.getenv('DB_PORT', '27017')
    db_name = os.getenv('DB_NAME', 'scibow')
    db_user = os.getenv('DB_USER', '')
    db_password = os.getenv('DB_PASSWORD', '')
    
    if db_user and db_password:
        return f"mongodb://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}?authSource=admin"
    return f"mongodb://{db_host}:{db_port}/{db_name}"


def get_client():
    """Get or create MongoDB client"""
    global _client
    if _client is None:
        db_url = get_database_url()
        _client = AsyncIOMotorClient(db_url)
    return _client


def get_db():
    """Get database instance"""
    global _db
    if _db is None:
        client = get_client()
        db_name = os.getenv('DB_NAME', 'scibow')
        _db = client[db_name]
    return _db


async def init_db():
    """Initialize database indexes"""
    try:
        db = get_db()
        
        await db.users.create_index("username", unique=True)
        await db.quiz_sessions.create_index("user_id")
        await db.quiz_sessions.create_index([("user_id", 1), ("ended_at", 1)])
        await db.answers.create_index("user_id")
        await db.answers.create_index("session_id")
        await db.answers.create_index("answered_at")
        
        print("✓ Database indexes created successfully")
    except Exception as e:
        print(f"⚠ Warning: Database initialization failed: {e}")
        raise


async def test_connection():
    """Test database connection"""
    try:
        client = get_client()
        await client.admin.command('ping')
        return True
    except Exception as e:
        print(f"Database connection error: {e}")
        return False
