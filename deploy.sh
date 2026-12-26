#!/usr/bin/env bash
# 在伺服器上執行：把 git 中心（origin）最新的 main 更新到執行中的網頁。
set -euo pipefail
cd "$(dirname "$0")"

before=$(git rev-parse HEAD)
git pull --ff-only origin main
after=$(git rev-parse HEAD)
if [ "$before" = "$after" ]; then
    echo "已經是最新版（${after:0:7}）。"
else
    git log --oneline "$before..$after"
fi

# 靜態檔每次請求都重讀，只有服務設定變更才需要重開
unit=/etc/systemd/system/credit-cards.service
new=$(sed -e "s|@USER@|$(id -un)|g" -e "s|@DIR@|$PWD|g" credit-cards.service)
if [ "$new" != "$(cat "$unit" 2>/dev/null)" ]; then
    echo "安裝 credit-cards.service..."
    printf '%s\n' "$new" | sudo tee "$unit" >/dev/null
    sudo systemctl daemon-reload
    sudo systemctl enable -q credit-cards
    sudo systemctl restart credit-cards
    sleep 2
fi
systemctl is-active credit-cards
curl -sf -o /dev/null -w "local http %{http_code}\n" http://127.0.0.1:8070/
