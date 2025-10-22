"""Centralized configuration loader.
Loads environment variables (from .env if present) and provides a Config object.
Sensitive defaults kept minimal; encourage .env usage.
"""
from __future__ import annotations
import os
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]
ENV_PATH = ROOT_DIR / '.env'
# Temporarily disable .env loading to avoid null character issues
# if ENV_PATH.exists():
#     load_dotenv(ENV_PATH)

class Config:
    # Flask / Security
    SECRET_KEY = os.getenv('FLASK_SECRET', 'dev_change_me')
    SESSION_COOKIE_NAME = os.getenv('SESSION_COOKIE_NAME', 'mm_session')
    WTF_CSRF_ENABLED = True

    # Database
    DATABASE_URL = os.getenv('DATABASE_URL', f'sqlite:///{ROOT_DIR / "data" / "logs" / "events.db"}')

    # Mail / Alerts
    MAIL_SERVER = os.getenv('MAIL_SERVER', 'localhost')
    MAIL_PORT = int(os.getenv('MAIL_PORT', '25'))
    MAIL_USE_TLS = os.getenv('MAIL_USE_TLS', 'false').lower() == 'true'
    MAIL_USERNAME = os.getenv('MAIL_USERNAME', '')
    MAIL_PASSWORD = os.getenv('MAIL_PASSWORD', '')
    ALERT_FROM_EMAIL = os.getenv('ALERT_FROM_EMAIL', 'alerts@example.com')
    ALERT_TO_EMAIL = os.getenv('ALERT_TO_EMAIL', 'dest@example.com')

    # Twilio
    TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID', '')
    TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN', '')
    TWILIO_FROM = os.getenv('TWILIO_FROM', '')
    ALERT_TO_PHONE = os.getenv('ALERT_TO_PHONE', '')

    # Video / Inference Settings
    VIDEO_SOURCE = os.getenv('VIDEO_SOURCE', '0')  # default to webcam index 0
    FRAME_INTERVAL = int(os.getenv('FRAME_INTERVAL', '1'))  # process every Nth frame
    SAVE_MEDIA = os.getenv('SAVE_MEDIA', 'true').lower() == 'true'

    # Paths
    MODELS_DIR = ROOT_DIR / 'models'
    DATA_DIR = ROOT_DIR / 'data'
    UPLOAD_DIR = DATA_DIR / 'uploads'

    # Async / Celery
    CELERY_BROKER_URL = os.getenv('CELERY_BROKER_URL', 'redis://localhost:6379/0')
    CELERY_RESULT_BACKEND = os.getenv('CELERY_RESULT_BACKEND', 'redis://localhost:6379/0')

    # Fusion weights (example defaults)
    FUSION_WEIGHTS = {
        'action': float(os.getenv('W_ACTION', '0.4')),
        'pose': float(os.getenv('W_POSE', '0.2')),
        'emotion': float(os.getenv('W_EMOTION', '0.2')),
        'audio': float(os.getenv('W_AUDIO', '0.2')),
    }

    @staticmethod
    def ensure_dirs():
        for p in [Config.DATA_DIR, Config.UPLOAD_DIR]:
            p.mkdir(parents=True, exist_ok=True)

Config.ensure_dirs()
