#!/bin/sh
set -e

# DB が存在しない場合のみ初期化する
if [ ! -f /data/numbers.db ]; then
    echo "[entrypoint] Initializing database..."
    DB_PATH=/data/numbers.db python init_db.py
fi

listen_host="${LISTEN_HOST:-0.0.0.0}"
echo "[entrypoint] Starting MADO-Queue on $listen_host:8000"
exec waitress-serve --host="$listen_host" --port=8000 app:app
