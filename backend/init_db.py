#!/usr/bin/env python3
"""
Initialize MongoDB database for Science Bowl Quiz application
"""

import asyncio
from backend.database import init_db, test_connection, get_database_url

async def main():
    print("Initializing Science Bowl Quiz database...")
    print(f"Database URL: {get_database_url().split('@')[1] if '@' in get_database_url() else get_database_url()}")
    
    try:
        connected = await test_connection()
        if not connected:
            print("✗ Cannot connect to MongoDB")
            print("\nMake sure:")
            print("  1. MongoDB server is running")
            print("  2. DB_HOST, DB_PORT, DB_NAME environment variables are set correctly")
            print("  3. If using authentication, DB_USER and DB_PASSWORD are set")
            return False
        
        await init_db()
        print("✓ Database indexes created successfully!")
        print("\nCollections ready:")
        print("  - users")
        print("  - quiz_sessions")
        print("  - answers")
        print("\nYou can now start using the application.")
        return True
    except Exception as e:
        print(f"✗ Error initializing database: {e}")
        print("\nMake sure MongoDB is running and accessible.")
        return False

if __name__ == '__main__':
    import sys
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
