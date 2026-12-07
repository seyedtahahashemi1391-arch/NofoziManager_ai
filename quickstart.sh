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

# Reject the earlier clipboard-command mistake and any obvious placeholder.
TOKEN_VALUE=""
if [[ -f .env ]]; then
  TOKEN_VALUE="$(sed -n 's/^SPLUS_BOT_TOKEN=//p' .env | head -n1)"
fi
if [[ -z "$TOKEN_VALUE" || "$TOKEN_VALUE" == PUT_* || "$TOKEN_VALUE" == YOUR_* || "$TOKEN_VALUE" == CHANGE_ME* || "$TOKEN_VALUE" != *:* || "$TOKEN_VALUE" == *[[:space:]]* || "$TOKEN_VALUE" == *'>'* || "$TOKEN_VALUE" == *termux-clipboard-get* ]]; then
  echo
  echo "توکن معتبر ربات را از پنل سروش‌پلاس وارد کن."
  read -rsp "SPLUS_BOT_TOKEN: " TOKEN
  echo
  if [[ -z "$TOKEN" || "$TOKEN" != *:* || "$TOKEN" == *[[:space:]]* || "$TOKEN" == *'>'* ]]; then
    echo "توکن خالی یا دارای قالب نامعتبر است؛ چیزی ذخیره نشد."
    exit 1
  fi
  export NEW_SPLUS_TOKEN="$TOKEN"
  python - <<'PY'
import os
from pathlib import Path

path = Path(".env")
lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
lines = [line for line in lines if not line.startswith("SPLUS_BOT_TOKEN=")]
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
path.write_text("\n".join(lines) + "\n", encoding="utf-8")
PY
  chmod 600 .env
  unset TOKEN NEW_SPLUS_TOKEN
fi

echo
echo "شناسه عددی مدیر را داری؟"
echo "بار اول اگر نداری، Enter بزن تا فقط دستور /id فعال باشد."
read -rp "ADMIN_ID (خالی = دریافت شناسه): " ADMIN
if [[ -n "$ADMIN" ]]; then
  if [[ ! "$ADMIN" =~ ^[0-9]+$ || "$ADMIN" == "0" ]]; then
    echo "شناسه باید یک عدد مثبت باشد."
    exit 1
  fi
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
chmod 600 .env

echo
echo "ربات در حال اجراست. در گفت‌وگوی خصوصی سروش‌پلاس /id را بفرست."
echo "برای توقف: Ctrl+C"
python -m app.bot
