import time
import logging

import pymysql
import redis

from config import Config

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Redis
# ---------------------------------------------------------------------------
redis_client = redis.Redis(
    host=Config.REDIS_HOST,
    port=Config.REDIS_PORT,
    db=Config.REDIS_DB,
    decode_responses=True,
)

# ---------------------------------------------------------------------------
# MySQL helpers
# ---------------------------------------------------------------------------

def get_db():
    """Get a new MySQL connection."""
    return pymysql.connect(
        host=Config.MYSQL_HOST,
        port=Config.MYSQL_PORT,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        database=Config.MYSQL_DB,
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
    )


def wait_for_db(retries=30, delay=2):
    """Block until MySQL is ready (used at startup)."""
    for i in range(retries):
        try:
            conn = get_db()
            conn.ping()
            conn.close()
            logger.info("MySQL connection established")
            return
        except Exception:
            logger.warning("Waiting for MySQL... (%d/%d)", i + 1, retries)
            time.sleep(delay)
    raise RuntimeError("Cannot connect to MySQL after %d retries" % retries)


def init_db():
    """Create tables if not exists."""
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS urls (
                    id          BIGINT AUTO_INCREMENT PRIMARY KEY,
                    short_code  VARCHAR(16)  NOT NULL UNIQUE,
                    original_url TEXT        NOT NULL,
                    created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    expires_at  DATETIME     DEFAULT NULL,
                    KEY idx_short_code (short_code)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS visits (
                    id          BIGINT AUTO_INCREMENT PRIMARY KEY,
                    url_id      BIGINT       NOT NULL,
                    ip          VARCHAR(45)  NOT NULL DEFAULT '',
                    user_agent  VARCHAR(512) NOT NULL DEFAULT '',
                    referer     VARCHAR(512) NOT NULL DEFAULT '',
                    visited_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    KEY idx_url_id (url_id),
                    KEY idx_visited_at (visited_at)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)
        logger.info("Database tables initialized")
    finally:
        conn.close()
