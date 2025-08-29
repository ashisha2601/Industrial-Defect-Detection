from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
import logging
from config.settings import get_settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global database client
client: AsyncIOMotorClient = None
database = None

async def init_mongodb():
    """Initialize MongoDB connection"""
    global client, database
    
    try:
        settings = get_settings()
        
        # Create MongoDB client with connection pooling
        client = AsyncIOMotorClient(
            settings.mongodb_url,
            maxPoolSize=10,
            minPoolSize=1,
            maxIdleTimeMS=30000,
            serverSelectionTimeoutMS=5000,
            connectTimeoutMS=10000
        )
        
        # Test connection
        await client.admin.command('ping')
        
        # Get database
        database = client[settings.mongodb_database]
        
        # Create indexes for better performance
        await create_indexes(database)
        
        logger.info(f"✅ MongoDB connected successfully to {settings.mongodb_database}")
        
    except (ConnectionFailure, ServerSelectionTimeoutError) as e:
        logger.error(f"❌ Failed to connect to MongoDB: {e}")
        raise e
    except Exception as e:
        logger.error(f"❌ Unexpected error connecting to MongoDB: {e}")
        raise e

async def create_indexes(db):
    """Create database indexes for better performance"""
    try:
        # Customer collection indexes
        await db.customers.create_index("email", unique=True)
        await db.customers.create_index("customerId", unique=True)
        
        # Defects collection indexes
        await db.defects.create_index("customerId")
        await db.defects.create_index("uploadedAt")
        await db.defects.create_index("defectDetected")
        
        # Uploads collection indexes
        await db.uploads.create_index("customerId")
        await db.uploads.create_index("uploadedAt")
        
        logger.info("✅ Database indexes created successfully")
        
    except Exception as e:
        logger.error(f"❌ Error creating indexes: {e}")

async def close_mongodb():
    """Close MongoDB connection"""
    global client
    
    if client:
        client.close()
        logger.info("🔌 MongoDB connection closed")

def get_database():
    """Get database instance"""
    if database is None:
        raise Exception("Database not initialized. Call init_mongodb() first.")
    return database

def get_client():
    """Get MongoDB client instance"""
    if client is None:
        raise Exception("MongoDB client not initialized. Call init_mongodb() first.")
    return client 