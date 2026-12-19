import os

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
_db_path = os.getenv("DB_PATH", "db/tasks.db")
DB_PATH = (
    _db_path
    if os.path.isabs(_db_path)
    else os.path.join(BASE_DIR, _db_path)
)


def get_bot_token() -> str:
    """Возвращает токен бота или сообщает, как его настроить."""
    if not BOT_TOKEN:
        raise RuntimeError(
            "Не найден BOT_TOKEN. Создайте файл .env по образцу .env_example"
        )
    return BOT_TOKEN
