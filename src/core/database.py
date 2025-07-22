from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo import MongoClient
from redis import asyncio as aioredis
from redis import Redis
from typing import Optional
import logging

from src.core.config import settings

logger = logging.getLogger(__name__)


class Database:
    """Database connection manager for MongoDB and Redis"""
    
    def __init__(self):
        self._mongo_client: Optional[AsyncIOMotorClient] = None
        self._mongo_db: Optional[AsyncIOMotorDatabase] = None
        self._sync_mongo_client: Optional[MongoClient] = None
        self._sync_mongo_db = None
        self._redis_client: Optional[aioredis.Redis] = None
        self._sync_redis_client: Optional[Redis] = None

    # MongoDB Async Methods
    async def connect_mongodb(self) -> AsyncIOMotorDatabase:
        """Connect to MongoDB (async)"""
        if not self._mongo_client:
            mongo_url = settings.mongodb_uri
            if settings.mongodb_username and settings.mongodb_password:
                mongo_url = mongo_url.replace(
                    "mongodb://",
                    f"mongodb://{settings.mongodb_username}:{settings.mongodb_password}@"
                )
            
            self._mongo_client = AsyncIOMotorClient(mongo_url)
            self._mongo_db = self._mongo_client[settings.mongodb_database]
            
            # Test connection
            await self._mongo_client.admin.command('ping')
            logger.info(f"Connected to MongoDB: {settings.mongodb_database}")
        
        return self._mongo_db

    async def disconnect_mongodb(self):
        """Disconnect from MongoDB (async)"""
        if self._mongo_client:
            self._mongo_client.close()
            self._mongo_client = None
            self._mongo_db = None
            logger.info("Disconnected from MongoDB")

    # MongoDB Sync Methods
    def connect_sync_mongodb(self):
        """Connect to MongoDB (sync)"""
        if not self._sync_mongo_client:
            mongo_url = settings.mongodb_uri
            if settings.mongodb_username and settings.mongodb_password:
                mongo_url = mongo_url.replace(
                    "mongodb://",
                    f"mongodb://{settings.mongodb_username}:{settings.mongodb_password}@"
                )
            
            self._sync_mongo_client = MongoClient(mongo_url)
            self._sync_mongo_db = self._sync_mongo_client[settings.mongodb_database]
            
            # Test connection
            self._sync_mongo_client.admin.command('ping')
            logger.info(f"Connected to MongoDB (sync): {settings.mongodb_database}")
        
        return self._sync_mongo_db

    def disconnect_sync_mongodb(self):
        """Disconnect from MongoDB (sync)"""
        if self._sync_mongo_client:
            self._sync_mongo_client.close()
            self._sync_mongo_client = None
            self._sync_mongo_db = None
            logger.info("Disconnected from MongoDB (sync)")

    # Redis Async Methods
    async def connect_redis(self) -> aioredis.Redis:
        """Connect to Redis (async)"""
        if not self._redis_client:
            self._redis_client = await aioredis.from_url(
                settings.redis_url,
                db=settings.redis_db,
                password=settings.redis_password,
                decode_responses=True
            )
            
            # Test connection
            await self._redis_client.ping()
            logger.info(f"Connected to Redis: {settings.redis_url}")
        
        return self._redis_client

    async def disconnect_redis(self):
        """Disconnect from Redis (async)"""
        if self._redis_client:
            await self._redis_client.close()
            self._redis_client = None
            logger.info("Disconnected from Redis")

    # Redis Sync Methods
    def connect_sync_redis(self) -> Redis:
        """Connect to Redis (sync)"""
        if not self._sync_redis_client:
            self._sync_redis_client = Redis.from_url(
                settings.redis_url,
                db=settings.redis_db,
                password=settings.redis_password,
                decode_responses=True
            )
            
            # Test connection
            self._sync_redis_client.ping()
            logger.info(f"Connected to Redis (sync): {settings.redis_url}")
        
        return self._sync_redis_client

    def disconnect_sync_redis(self):
        """Disconnect from Redis (sync)"""
        if self._sync_redis_client:
            self._sync_redis_client.close()
            self._sync_redis_client = None
            logger.info("Disconnected from Redis (sync)")

    # Convenience Methods
    async def connect_all(self):
        """Connect to all databases"""
        await self.connect_mongodb()
        await self.connect_redis()

    async def disconnect_all(self):
        """Disconnect from all databases"""
        await self.disconnect_mongodb()
        await self.disconnect_redis()

    def connect_all_sync(self):
        """Connect to all databases (sync)"""
        self.connect_sync_mongodb()
        self.connect_sync_redis()

    def disconnect_all_sync(self):
        """Disconnect from all databases (sync)"""
        self.disconnect_sync_mongodb()
        self.disconnect_sync_redis()

    # Properties
    @property
    def mongodb(self) -> Optional[AsyncIOMotorDatabase]:
        """Get MongoDB database instance"""
        return self._mongo_db

    @property
    def redis(self) -> Optional[aioredis.Redis]:
        """Get Redis client instance"""
        return self._redis_client

    @property
    def sync_mongodb(self):
        """Get sync MongoDB database instance"""
        return self._sync_mongo_db

    @property
    def sync_redis(self) -> Optional[Redis]:
        """Get sync Redis client instance"""
        return self._sync_redis_client


# Global database instance
db = Database()