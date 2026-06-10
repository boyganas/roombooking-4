import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'oum-room-booking-secret-key-2024')
    SESSION_TIMEOUT = int(os.getenv('SESSION_TIMEOUT', 30))

    # Database configuration
    DB_TYPE = os.getenv('DB_TYPE', 'sqlite')

    if DB_TYPE == 'mariadb':
        DB_HOST = os.getenv('DB_HOST', 'localhost')
        DB_PORT = int(os.getenv('DB_PORT', 3306))
        DB_NAME = os.getenv('DB_NAME', 'oum_booking')
        DB_USER = os.getenv('DB_USER', 'root')
        DB_PASSWORD = os.getenv('DB_PASSWORD', '')
        SQLALCHEMY_DATABASE_URI = (
            f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
        )
    else:
        DB_PATH = os.getenv('DB_PATH', 'dev.db')
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{DB_PATH}"
