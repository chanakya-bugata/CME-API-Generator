import os
from typing import Optional

class Config:
    """Application configuration"""
    
    # GCP Configuration
    GOOGLE_CLOUD_PROJECT: str = os.getenv("GOOGLE_CLOUD_PROJECT", "your-gcp-project-id")
    GOOGLE_APPLICATION_CREDENTIALS: Optional[str] = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    
    # JWT Configuration
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-here")
    TOKEN_EXPIRY_HOURS: int = int(os.getenv("TOKEN_EXPIRY_HOURS", "24"))
    
    # Application Configuration
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    
    # Storage Configuration
    STORAGE_DIR: str = os.getenv("STORAGE_DIR", "storage")
    
    # API Configuration
    API_BASE_PATH: str = "/api/v1"
    MAX_FILE_SIZE: int = 100 * 1024 * 1024  # 100MB
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = int(os.getenv("RATE_LIMIT_PER_MINUTE", "100"))
    RATE_LIMIT_PER_HOUR: int = int(os.getenv("RATE_LIMIT_PER_HOUR", "1000"))
    
    @classmethod
    def validate(cls) -> bool:
        """Validate configuration"""
        required_vars = [
            "GOOGLE_CLOUD_PROJECT",
            "SECRET_KEY"
        ]
        
        for var in required_vars:
            if not getattr(cls, var):
                print(f"Warning: {var} is not set")
                return False
        
        return True

# Global configuration instance
config = Config()
