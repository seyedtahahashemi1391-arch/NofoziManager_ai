from dataclasses import dataclass
import os
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    splus_bot_token: str
    admin_id: int
    database_path: str
    bot_name: str
    game_display_name: str


def load_settings() -> Settings:
    load_dotenv()
    token = os.getenv("SPLUS_BOT_TOKEN", "").strip()
    admin_raw = os.getenv("ADMIN_ID", "").strip()

    if (not token or token.startswith(("PUT_", "YOUR_", "CHANGE_ME"))
            or ":" not in token or any(ch.isspace() for ch in token)
            or ">" in token or "termux-clipboard-get" in token):
        raise RuntimeError("SPLUS_BOT_TOKEN is missing or malformed. Re-enter the real SoroushPlus bot token.")
    if not admin_raw.isdigit():
        raise RuntimeError("ADMIN_ID must be numeric. Use 0 for first-time ID discovery.")

    database_path = os.getenv("DATABASE_PATH", "data/nofozi.sqlite3").strip()
    Path(database_path).parent.mkdir(parents=True, exist_ok=True)

    return Settings(
        splus_bot_token=token,
        admin_id=int(admin_raw),
        database_path=database_path,
        bot_name=os.getenv("BOT_NAME", "Nofozi Manager").strip(),
        game_display_name=os.getenv("GAME_DISPLAY_NAME", "Nɇptøn").strip(),
    )
