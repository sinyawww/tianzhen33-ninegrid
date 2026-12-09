# 九宮格小組積分賽（天鎮堂 33 周年）

- `src/deck.html`：唯一原始檔。所有修改都改這裡。
- `draft/`：草稿（左上角顯示「草稿＋建置時間」）。`python3 tools/build.py draft`
- `pre-play/`：試玩版＝線上版＋離線版（字型內嵌）。定案後才跑 `python3 tools/build.py preplay`
- 根目錄：正式版，定稿前是「即將開放」頁，有工作人員試玩入口。

網址只在工作人員之間傳。

## 主持稿 `host/`

- `host/index.html`：主持稿手機版／A5 列印頁（`?print=1`）。內容即時讀 Google 文件「天鎮堂33週年_主持人主持稿（線上版）」，透過 Apps Script（`host/Code.gs`）轉成 JSON。
- 文件格式：標題 1「現場主持稿」底下，每個環節一個標題 2（`時間　環節名`）；台詞「主持人名＋全形空格＋台詞」；`【執行提示】` 開頭為提示。
