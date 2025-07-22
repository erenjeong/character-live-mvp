from supabase import create_client, Client
from typing import Optional, Dict, Any, List
import logging

from src.core.config import settings

logger = logging.getLogger(__name__)


class SupabaseClient:
    """Supabase client wrapper"""
    
    def __init__(self):
        self.client: Optional[Client] = None
        self._initialize()
    
    def _initialize(self):
        """Initialize Supabase client"""
        if not settings.supabase_url or not settings.supabase_key:
            logger.warning("Supabase credentials not configured")
            return
        
        try:
            self.client = create_client(
                settings.supabase_url,
                settings.supabase_key
            )
            logger.info("Supabase client initialized")
        except Exception as e:
            logger.error(f"Failed to initialize Supabase client: {e}")
    
    async def get_user(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user by ID"""
        if not self.client:
            return None
        
        try:
            response = self.client.table("users").select("*").eq("id", user_id).single().execute()
            return response.data
        except Exception as e:
            logger.error(f"Error getting user: {e}")
            return None
    
    async def create_user(self, user_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create a new user"""
        if not self.client:
            return None
        
        try:
            response = self.client.table("users").insert(user_data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            return None
    
    async def update_user(self, user_id: str, update_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update user data"""
        if not self.client:
            return None
        
        try:
            response = self.client.table("users").update(update_data).eq("id", user_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            logger.error(f"Error updating user: {e}")
            return None
    
    async def query_table(self, table_name: str, filters: Optional[Dict[str, Any]] = None, 
                         limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """Query any table with filters"""
        if not self.client:
            return []
        
        try:
            query = self.client.table(table_name).select("*")
            
            if filters:
                for key, value in filters.items():
                    query = query.eq(key, value)
            
            if limit:
                query = query.limit(limit)
            
            response = query.execute()
            return response.data
        except Exception as e:
            logger.error(f"Error querying table {table_name}: {e}")
            return []
    
    async def insert_data(self, table_name: str, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Insert data into a table"""
        if not self.client:
            return None
        
        try:
            response = self.client.table(table_name).insert(data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            logger.error(f"Error inserting into {table_name}: {e}")
            return None
    
    async def upload_file(self, bucket_name: str, file_path: str, file_data: bytes) -> Optional[str]:
        """Upload file to Supabase storage"""
        if not self.client:
            return None
        
        try:
            response = self.client.storage.from_(bucket_name).upload(file_path, file_data)
            if response:
                public_url = self.client.storage.from_(bucket_name).get_public_url(file_path)
                return public_url
            return None
        except Exception as e:
            logger.error(f"Error uploading file: {e}")
            return None
    
    async def get_file_url(self, bucket_name: str, file_path: str) -> Optional[str]:
        """Get public URL for a file"""
        if not self.client:
            return None
        
        try:
            return self.client.storage.from_(bucket_name).get_public_url(file_path)
        except Exception as e:
            logger.error(f"Error getting file URL: {e}")
            return None
    
    def realtime_subscribe(self, table_name: str, callback):
        """Subscribe to realtime updates"""
        if not self.client:
            return None
        
        try:
            channel = self.client.channel(f"public:{table_name}")
            channel.on("*", callback).subscribe()
            return channel
        except Exception as e:
            logger.error(f"Error subscribing to realtime: {e}")
            return None


# Global Supabase client instance
supabase_client = SupabaseClient()