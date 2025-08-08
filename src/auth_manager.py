import jwt
import time
from typing import Dict, Optional, Any
from datetime import datetime, timedelta
import hashlib
import secrets

class AuthManager:
    def __init__(self):
        """Initialize the authentication manager"""
        self.secret_key = "your-secret-key-here"  # In production, use environment variable
        self.algorithm = "HS256"
        self.token_expiry_hours = 24
        self.api_keys = {}  # In production, use a database
    
    async def verify_token(self, token: str) -> bool:
        """Verify JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return True
        except jwt.ExpiredSignatureError:
            return False
        except jwt.InvalidTokenError:
            return False
    
    async def create_token(self, user_id: str, permissions: list = None) -> str:
        """Create JWT token for user"""
        payload = {
            "user_id": user_id,
            "permissions": permissions or [],
            "exp": datetime.utcnow() + timedelta(hours=self.token_expiry_hours),
            "iat": datetime.utcnow()
        }
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
    
    async def decode_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Decode JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except jwt.InvalidTokenError:
            return None
    
    async def create_api_key(self, user_id: str, name: str = None) -> str:
        """Create API key for user"""
        api_key = secrets.token_urlsafe(32)
        key_hash = hashlib.sha256(api_key.encode()).hexdigest()
        
        self.api_keys[key_hash] = {
            "user_id": user_id,
            "name": name or f"API Key {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}",
            "created_at": datetime.utcnow(),
            "last_used": None
        }
        
        return api_key
    
    async def verify_api_key(self, api_key: str) -> bool:
        """Verify API key"""
        key_hash = hashlib.sha256(api_key.encode()).hexdigest()
        return key_hash in self.api_keys
    
    async def get_user_from_api_key(self, api_key: str) -> Optional[str]:
        """Get user ID from API key"""
        key_hash = hashlib.sha256(api_key.encode()).hexdigest()
        if key_hash in self.api_keys:
            self.api_keys[key_hash]["last_used"] = datetime.utcnow()
            return self.api_keys[key_hash]["user_id"]
        return None
    
    async def revoke_api_key(self, api_key: str) -> bool:
        """Revoke API key"""
        key_hash = hashlib.sha256(api_key.encode()).hexdigest()
        if key_hash in self.api_keys:
            del self.api_keys[key_hash]
            return True
        return False
    
    async def list_api_keys(self, user_id: str) -> list:
        """List API keys for user"""
        user_keys = []
        for key_hash, key_data in self.api_keys.items():
            if key_data["user_id"] == user_id:
                user_keys.append({
                    "name": key_data["name"],
                    "created_at": key_data["created_at"],
                    "last_used": key_data["last_used"]
                })
        return user_keys
