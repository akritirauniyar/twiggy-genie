
import os

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

PROJECT_DIR = os.path.dirname(BASE_DIR)

DATA_DIR = os.path.join(PROJECT_DIR, "data")

DATABASE_URL = "sqlite:///./twiggy.db"

APP_NAME = "Twiggy Genie"
APP_VERSION = "1.0.0"
