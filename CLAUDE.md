# 台灣信用卡 2026／2027 對照

- 一律用繁體中文回覆使用者。
- 整個網站就是 `docs/index.html`（HTML＋CSS＋原生 JS，資料寫在頁面的陣列裡，沒有建置步驟）。自架伺服器只提供 `docs/`。
- 這個 repo 會公開：IP、部署位置、個人資訊只寫在 `CLAUDE.local.md`，不進 git。
- 首推只從已公告 2027 回饋的卡選；查不到的條件寫「未查到」，不要猜。
- 改完內容要同步更新頁首的資料日期。
- `deploy.sh` 在伺服器上執行：拉最新版、安裝 systemd 服務、檢查網頁。
- 每週五有雲端排程照 `RECHECK.md` 查核，推到 `claude/` 分支；`.github/workflows/recheck.yml` 檢查後併入 GitHub `main`，伺服器的 `credit-cards-sync.timer` 每小時抓一次（`tools/sync.sh`）。所以改之前先 `git pull`；改完兩個 remote 都要推，否則同步會因分岔停下。
- `tools/check.py 新檔 舊檔` 會擋下程式邏輯的改動。人工改版時只跑 `check.py 新檔`。
