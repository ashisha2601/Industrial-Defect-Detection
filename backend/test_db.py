#!/usr/bin/env python3
"""
Test MongoDB connection and basic operations
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError

async def test_mongodb():
    """Test MongoDB connection"""
    try:
        print("🧪 Testing MongoDB connection...")
        
        # Create client
        client = AsyncIOMotorClient(
            "mongodb://localhost:27017",
            serverSelectionTimeoutMS=5000,
            connectTimeoutMS=10000
        )
        
        # Test connection
        await client.admin.command('ping')
        print("✅ MongoDB connection successful")
        
        # Get database
        db = client.defect_ai_db
        print(f"✅ Database '{db.name}' accessed")
        
        # Test collection operations
        collection = db.test_collection
        
        # Insert test document
        result = await collection.insert_one({"test": "data", "timestamp": "now"})
        print(f"✅ Insert successful: {result.inserted_id}")
        
        # Find document
        doc = await collection.find_one({"test": "data"})
        print(f"✅ Find successful: {doc}")
        
        # Clean up
        await collection.delete_one({"test": "data"})
        print("✅ Cleanup successful")
        
        # Close connection
        client.close()
        print("✅ Connection closed")
        
        return True
        
    except (ConnectionFailure, ServerSelectionTimeoutError) as e:
        print(f"❌ MongoDB connection failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    asyncio.run(test_mongodb()) 