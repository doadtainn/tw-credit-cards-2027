#!/usr/bin/env bash
# 在伺服器上由 credit-cards-sync.timer 執行：把 GitHub main 的每週查核結果更新到網站。
# 只接受網頁內容與查核紀錄的變更，再檢查一次才上線；其他檔案有變更就停下。
set -euo pipefail
cd "$(dirname "$0")/.."

git fetch -q origin main
git fetch -q https://github.com/doadtainn/tw-credit-cards-2027.git main
new=$(git rev-parse FETCH_HEAD)
cur=$(git rev-parse origin/main)
if git merge-base --is-ancestor "$new" "$cur"; then
    echo "沒有新內容。"
    exit 0
fi
git merge-base --is-ancestor "$cur" "$new" || { echo "GitHub 與 git 中心分岔，需要人工處理。"; exit 1; }
other=$(git diff --name-only "$cur" "$new" | grep -vxE 'docs/index\.html|RECHECK-LOG\.md' || true)
[ -z "$other" ] || { echo "改到不允許的檔案，沒有更新：$other"; exit 1; }

tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
git show "$new:docs/index.html" > "$tmp/new.html"
git show "$cur:docs/index.html" > "$tmp/old.html"
python3 tools/check.py "$tmp/new.html" "$tmp/old.html"

git push -q origin "$new:refs/heads/main"
git pull -q --ff-only origin main
echo "已更新到 ${new:0:7}。"
