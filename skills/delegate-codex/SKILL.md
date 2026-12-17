---
name: delegate-codex
description: 將一個明確的開發任務委派給本機 Codex CLI，撰寫任務規格、追蹤執行並驗收改動。適用於使用者要求把獨立開發任務交給 Codex 處理時。
---

# Delegate to Codex

## 準備環境

確認本機可執行 `codex --version`，並依 CLI 提示完成登入。使用已安裝版本的 `codex exec --help` 確認參數。若專案需要指定模型，使用目前環境有權限使用的模型。

## 委派流程

1. 將任務規格寫到暫存工作區，列出目標、背景、允許修改的檔案、限制、完成條件與驗證指令。只提供完成任務所需的內容。若主工作區同時有其他改動，為委派任務使用獨立的 Git worktree，或先協調檔案範圍。
2. 記下工作區的基準 commit 和現有改動。以下範例假設已將 `project_dir`、`task_file` 與 `result_file` 設成絕對路徑。

   ```bash
   codex exec --sandbox workspace-write -C "$project_dir" \
     --output-last-message "$result_file" - < "$task_file"
   ```

   唯讀調查使用 `--sandbox read-only`。把執行權限限制在已授權的任務範圍。
3. 等待程序結束，檢查結束狀態及結果檔。用 `git status --short` 找出新增檔案與狀態變更，比對基準 commit 的 diff，逐檔審查正確性和範圍。執行規格中的驗證指令。
4. 若結果需要修正，在同一工作區以 `codex exec resume <SESSION_ID> "<具體回饋>"` 續跑指定 session。驗收後回報改動和測試結果，並指出仍待處理的事項。提交與推送依原任務的授權辦理。

參考 [Codex CLI 非互動模式](https://learn.chatgpt.com/docs/non-interactive-mode)。
