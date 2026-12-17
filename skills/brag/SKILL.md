---
name: brag
description: 掃描 git 歷史與近期工作，產生一份成就紀錄（brag document）。適用於「整理我最近做了什麼」、「產生工作總結」、「準備績效回顧」。可帶時間範圍參數，例如 /brag 2 weeks 或 /brag 3 months。
---

# Brag Document 產生器

從 git 歷史整理出一份「成就紀錄」——把技術性的 commit 轉譯成人話，凸顯影響力與價值，而不是流水帳。

## 參數

`$ARGUMENTS` 是時間範圍（例如 `2 weeks`、`3 months`、`2026-01-01`）。未提供時預設 **1 month**。

## 執行步驟

1. **蒐集原始資料**（以下指令可平行執行）：
   ```bash
   git log --since="<範圍>" --fixed-strings --author="$(git config user.email)" --oneline --no-merges
   git log --since="<範圍>" --fixed-strings --author="$(git config user.email)" --shortstat --no-merges
   git branch -a --sort=-committerdate | head -20
   ```
   - 先確認 `git config user.email` 有值，而且是這次要盤點的作者。若有多個已確認的作者信箱，可傳入多個 `--author`。若無法確認作者，先釐清再執行篩選。
   - 盤點目前的 repo，並依使用者指定範圍納入其他專案。
   - 有 `gh` 可用時，補充 PR 資訊：`gh pr list --author "@me" --state all --limit 30 --json title,mergedAt,url`

2. **分類與提煉**：把 commit 依主題分組（功能、修復、基礎建設、重構、文件），每組提煉出 2-5 個「成就條目」。每個條目要：
   - 用**成果**開頭，不是動作。「讓部署時間從 10 分鐘降到 2 分鐘」優於「修改了 CI 設定」。
   - 說明**為什麼重要**（影響了誰、避免了什麼風險、解鎖了什麼後續工作）。
   - 保留可追溯的證據（commit hash 或 PR 連結）。
   - 資訊不足以判斷影響力時，就照實寫技術成果，不要編造數字或影響。

3. **輸出**：寫入專案根目錄的 `BRAG.md`（已存在則將新內容加在最上方，保留舊紀錄），格式：

   ```markdown
   # 成就紀錄

   ## <起日> ～ <迄日>（產生於 <今天日期>）

   ### 🚀 重點成就
   （挑 2-3 個最有份量的，各一段話）

   ### 功能開發
   - <成果描述>（`abc1234`）

   ### 基礎建設與品質
   - ...

   ### 統計
   - N 個 commits、+X/-Y 行、涉及 Z 個主要模組
   ```

4. **收尾**：在對話中用繁體中文摘要重點成就，並提醒使用者可以補充 git 看不到的貢獻（code review、幫同事解決問題、規劃討論等），口述後由你補進 `BRAG.md`。

## 原則

- 誠實優先：不誇大、不虛構指標；沒有數據就描述質性影響。
- 讀者是「未來要幫你寫評估的人」：避免只有自己看得懂的內部代號，第一次出現時加一句背景說明。
