#!/usr/bin/env bash
set -euo pipefail

if [[ ! -f requirements.txt || ! -d app ]]; then
  echo "خطا: این اسکریپت را از پوشه اصلی پروژه اجرا کن."
  exit 1
fi

if ! command -v python3.12 >/dev/null 2>&1; then
  echo "Python 3.12 پیدا نشد. این نسخه را در Ubuntu داخل proot اجرا کن."
  exit 1
fi

if [[ ! -d .venv ]]; then
  python3.12 -m venv .venv
fi
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

TOKEN_VALUE=""
if [[ -f .env ]]; then
  TOKEN_VALUE="$(sed -n 's/^SPLUS_BOT_TOKEN=//p' .env | head -n1)"
fi

if [[ -z "$TOKEN_VALUE" || "$TOKEN_VALUE" == PUT_YOUR* || "$TOKEN_VALUE" == YOUR_* || "$TOKEN_VALUE" == CHANGE_ME* ]]; then
  echo
  echo "توکن ربات را از پنل سروش‌پلاس وارد کن؛ هنگام تایپ نمایش داده نمی‌شود."
  read -rsp "SPLUS_BOT_TOKEN: " TOKEN
  echo
  if [[ -z "$TOKEN" ]]; then echo "توکن خالی است."; exit 1; fi
  export NEW_SPLUS_TOKEN="$TOKEN"
  python - <<'PY'
import os
from pathlib import Path

path = Path(".env")
lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
updated = False
for i, line in enumerate(lines):
    if line.startswith("SPLUS_BOT_TOKEN="):
        lines[i] = "SPLUS_BOT_TOKEN=" + os.environ["NEW_SPLUS_TOKEN"]
        updated = True
        break
if not updated:
    lines.insert(0, "SPLUS_BOT_TOKEN=" + os.environ["NEW_SPLUS_TOKEN"])
defaults = {
    "ADMIN_ID": "0",
    "DATABASE_PATH": "data/nofozi.sqlite3",
    "BOT_NAME": "Nofozi Manager",
    "GAME_DISPLAY_NAME": "Nɇptøn",
}
for key, value in defaults.items():
    if not any(line.startswith(key + "=") for line in lines):
        lines.append(key + "=" + value)
path.write_text("\\n".join(lines) + "\\n", encoding="utf-8")
PY
  chmod 600 .env
  unset TOKEN NEW_SPLUS_TOKEN
fi
echo
echo "شناسه عددی مدیر را داری؟"
echo "بار اول اگر نداری، فقط Enter بزن تا ربات موقتاً دستور /id را پاسخ دهد."
read -rp "ADMIN_ID (فعلاً خالی = دریافت شناسه): " ADMIN
if [[ -n "$ADMIN" ]]; then
  if [[ ! "$ADMIN" =~ ^[0-9]+$ ]]; then echo "شناسه باید فقط عدد باشد."; exit 1; fi
  if grep -q '^ADMIN_ID=' .env; then
    sed -i "s/^ADMIN_ID=.*/ADMIN_ID=$ADMIN/" .env
  else
    printf '\nADMIN_ID=%s\n' "$ADMIN" >> .env
  fi
else
  if grep -q '^ADMIN_ID=' .env; then
    sed -i 's/^ADMIN_ID=.*/ADMIN_ID=0/' .env
  else
    printf '\nADMIN_ID=0\n' >> .env
  fi
fi

echo
echo "ربات در حال اجراست. در سروش‌پلاس /id را بفرست."
echo "برای توقف: Ctrl+C"
python -m app.bot
