import os


class Config:
    """App configuration from environment variables."""

    # MySQL
    MYSQL_HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
    MYSQL_PORT = int(os.getenv("MYSQL_PORT", 3306))
    MYSQL_USER = os.getenv("MYSQL_USER", "shorturl")
    MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "shorturl123")
    MYSQL_DB = os.getenv("MYSQL_DB", "shorturl")

    # Redis
    REDIS_HOST = os.getenv("REDIS_HOST", "127.0.0.1")
    REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
    REDIS_DB = int(os.getenv("REDIS_DB", 0))

    # App
    APP_HOST = os.getenv("APP_HOST", "0.0.0.0")
    APP_PORT = int(os.getenv("APP_PORT", 5000))
    SHORT_CODE_LENGTH = int(os.getenv("SHORT_CODE_LENGTH", 6))
    BASE_URL = os.getenv("BASE_URL", "http://localhost")

    # Cache TTL (seconds)
    CACHE_TTL = int(os.getenv("CACHE_TTL", 3600))
