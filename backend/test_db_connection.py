#!/usr/bin/env python3
"""Test MongoDB connection"""

import asyncio
from backend.database import get_database_url, test_connection

async def main():
    print("Testing MongoDB connection...")
    print(f"Database URL: {get_database_url().split('@')[1] if '@' in get_database_url() else get_database_url()}")
    
    try:
        connected = await test_connection()
        if connected:
            print("✓ Database connection successful!")
            return True
        else:
            print("✗ Database connection failed")
            print("\nTroubleshooting:")
            print("1. Make sure MongoDB is running: brew services start mongodb-community (macOS) or sudo systemctl start mongod (Linux)")
            print("2. Check environment variables: DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD")
            return False
    except Exception as e:
        print(f"✗ Database connection error: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure MongoDB is running")
        print("2. Check environment variables")
        return False

if __name__ == '__main__':
    import sys
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
