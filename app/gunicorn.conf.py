import os

# Bind
bind = "0.0.0.0:" + os.getenv("APP_PORT", "5000")

# Workers
workers = int(os.getenv("GUNICORN_WORKERS", 2))

# Logging
accesslog = "-"
errorlog = "-"
loglevel = "info"

# Preload app so init_db runs once
preload_app = True
