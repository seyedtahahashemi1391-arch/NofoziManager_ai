import asyncio
import logging

from aiosplus import Bot, Dispatcher
from aiosplus.filters import Command, CommandStart
from aiosplus.types import Message
from aiosplus.utils import ReplyKeyboardBuilder

from app.config import load_settings
from app.database import Database

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("nofozi-manager")

settings = load_settings()
db = Database(settings.database_path)
bot = Bot(token=settings.splus_bot_token)
dp = Dispatcher()


def sender_id(message: Message):
    sender = getattr(message, "from_user", None)
    return getattr(sender, "id", None) if sender else None


def is_admin(message: Message) -> bool:
    return sender_id(message) == settings.admin_id


async def deny(message: Message) -> None:
    await message.answer("⛔ این ربات خصوصی است و فقط مدیر اجازه استفاده دارد.")


async def admin_only(message: Message) -> bool:
    if not is_admin(message):
        await deny(message)
        return False
    return True


def main_keyboard():
    builder = ReplyKeyboardBuilder()
    builder.button(text="📊 وضعیت")
    builder.button(text="📋 پیش‌نویس اتاق‌ها")
    builder.button(text="ℹ️ راهنما")
    builder.adjust(2, 1)
    return builder.as_markup(resize_keyboard=True)


@dp.message(Command("id"))
async def show_sender_id(message: Message):
    user_id = sender_id(message)
    if user_id is None:
        await message.answer("شناسه از پیام دریافت نشد؛ لطفاً پیام خصوصی بفرست.")
        return
    await message.answer(f"شناسه عددی شما: {user_id}\nاین شناسه را فقط در تنظیم ADMIN_ID قرار بده.")


@dp.message(CommandStart())
async def start(message: Message):
    if not await admin_only(message):
        return
    await message.answer(
        f"🪐 {settings.bot_name}\n"
        f"نام نمایشی انتخاب‌شده: {settings.game_display_name}\n\n"
        "این نسخه فقط پیش‌نویس‌ها را محلی ذخیره می‌کند و به سرور بازی وصل نیست.",
        reply_markup=main_keyboard(),
    )


@dp.message(Command("help"))
async def help_command(message: Message):
    if not await admin_only(message):
        return
    await message.answer(
        "راهنما:\n"
        "/status — وضعیت پنل\n"
        "/room 8 2 — ثبت پیش‌نویس برای ۸ بازیکن و ۲ نفوذی\n"
        "/rooms — نمایش پیش‌نویس‌ها\n"
        "/delete 1 — حذف پیش‌نویس شماره ۱\n\n"
        "همچنین از دکمه‌های منو استفاده کن. این فرمان‌ها در بازی اتاق واقعی ایجاد نمی‌کنند."
    )


@dp.message(Command("status"))
async def status_command(message: Message):
    if not await admin_only(message):
        return
    await message.answer(
        f"🟢 پنل فعال\nپیش‌نویس‌های محلی: {db.count()}\nاتصال به بازی: غیرفعال"
    )


@dp.message(Command("room"))
async def create_room_draft(message: Message):
    if not await admin_only(message):
        return
    parts = (message.text or "").split()
    if len(parts) != 3:
        await message.answer("فرمت صحیح: /room 8 2")
        return
    try:
        players, impostors = int(parts[1]), int(parts[2])
        room_id = db.add_room(players, impostors)
    except (ValueError, TypeError) as exc:
        await message.answer(f"ورودی نامعتبر است: {exc}")
        return
    await message.answer(
        f"✅ پیش‌نویس محلی شماره {room_id} ثبت شد.\n"
        f"بازیکنان: {players}\nنفوذی‌ها: {impostors}\n"
        "این مورد هنوز اتاق واقعی بازی نیست."
    )


@dp.message(Command("rooms"))
async def list_room_drafts(message: Message):
    if not await admin_only(message):
        return
    rooms = db.list_rooms()
    if not rooms:
        await message.answer("هنوز پیش‌نویس اتاقی ثبت نشده است.")
        return
    lines = ["📋 پیش‌نویس‌های محلی:"]
    for room in rooms[:30]:
        lines.append(
            f"#{room['id']} | بازیکن: {room['players']} | نفوذی: {room['impostors']} | {room['created_at']}"
        )
    await message.answer("\n".join(lines)[:3500])


@dp.message(Command("delete"))
async def delete_room_draft(message: Message):
    if not await admin_only(message):
        return
    parts = (message.text or "").split()
    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("فرمت صحیح: /delete 1")
        return
    deleted = db.delete_room(int(parts[1]))
    await message.answer("🗑️ پیش‌نویس حذف شد." if deleted else "چنین پیش‌نویسی پیدا نشد.")


@dp.message()
async def menu_fallback(message: Message):
    if not await admin_only(message):
        return
    text = (message.text or "").strip()
    if text == "📊 وضعیت":
        await status_command(message)
    elif text == "📋 پیش‌نویس اتاق‌ها":
        await list_room_drafts(message)
    elif text == "ℹ️ راهنما":
        await help_command(message)
    else:
        await message.answer("دستور شناخته نشد. برای راهنما /help را بفرست.")


async def main():
    logger.info("Starting private SoroushPlus bot")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
