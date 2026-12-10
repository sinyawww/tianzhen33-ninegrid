/**
 * 天鎮 33 主持稿：把 Google 文件轉成 JSON，給手機網頁 / A5 列印頁讀取。
 * 部署：部署 → 新增部署作業 → 網頁應用程式；執行身分「我」、存取權「所有人」。
 * 第一次請先執行 setup()（授權＋每 15 分鐘記錄一次改動）。
 */
const DOC_ID = '1kxfnNtr-5gneQfe3ur66heYc_Bd2NBJFpc75xNjp7K4';

function doGet() {
  const data = buildData_();
  return ContentService.createTextOutput(JSON.stringify(data))
    .setMimeType(ContentService.MimeType.JSON);
}

/** 執行一次：完成授權，並建立每 15 分鐘的改動紀錄排程。 */
function setup() {
  ScriptApp.getProjectTriggers().forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('track').timeBased().everyMinutes(15).create();
  track();
}

/** 排程用：讀一次文件，記下哪些句子是新的。 */
function track() { buildData_(); }

function buildData_() {
  const doc = DocumentApp.openById(DOC_ID);
  const body = doc.getBody();
  const H = DocumentApp.ParagraphHeading;
  const blocks = [];
  for (let i = 0; i < body.getNumChildren(); i++) {
    const el = body.getChild(i);
    const type = el.getType();
    if (type === DocumentApp.ElementType.PARAGRAPH || type === DocumentApp.ElementType.LIST_ITEM) {
      const p = type === DocumentApp.ElementType.PARAGRAPH ? el.asParagraph() : el.asListItem();
      const text = p.getText().replace(/\s+$/, '');
      if (!text) continue;
      const h = p.getHeading();
      const k = h === H.HEADING1 ? 'h1' : h === H.HEADING2 ? 'h2' : h === H.HEADING3 ? 'h3'
              : h === H.TITLE ? 'title' : h === H.SUBTITLE ? 'subtitle' : 'p';
      const blk = { k: k, t: text };
      const bo = boldRanges_(p, text.length);
      if (bo.length) blk.bo = bo;
      blocks.push(blk);
    } else if (type === DocumentApp.ElementType.TABLE) {
      const tb = el.asTable(), rows = [];
      for (let r = 0; r < tb.getNumRows(); r++) {
        const row = tb.getRow(r), cells = [];
        for (let c = 0; c < row.getNumCells(); c++) cells.push(row.getCell(c).getText().trim());
        if (cells.some(Boolean)) rows.push(cells);
      }
      if (rows.length) blocks.push({ k: 'table', rows: rows });
    }
  }
  stampChanges_(blocks);
  return {
    name: doc.getName(),
    updated: DriveApp.getFileById(DOC_ID).getLastUpdated().toISOString(),
    fetched: new Date().toISOString(),
    blocks: blocks
  };
}

/** 找出段落裡的粗體區段，回傳 [[起, 迄], …]（迄不含）。網頁只把台詞部分的粗體顯示出來。 */
function boldRanges_(p, len) {
  const t = p.editAsText(), idx = t.getTextAttributeIndices(), out = [];
  for (let j = 0; j < idx.length; j++) {
    const a = idx[j], z = Math.min(j + 1 < idx.length ? idx[j + 1] : len, len);
    if (a >= z || !t.isBold(a)) continue;
    if (out.length && out[out.length - 1][1] === a) out[out.length - 1][1] = z; else out.push([a, z]);
  }
  return out;
}

/** 每句記下「第一次出現的時間」（s，毫秒）。第一次建立時全部當作舊句（s=0）。 */
function stampChanges_(blocks) {
  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const props = PropertiesService.getScriptProperties();
    const raw = props.getProperty('seen');
    const first = !raw;
    const seen = raw ? JSON.parse(raw) : {};
    const now = Date.now(), next = {};
    blocks.forEach(b => {
      const key = hash_(b.k + '|' + (b.t || JSON.stringify(b.rows)));
      const s = key in seen ? seen[key] : (first ? 0 : now);
      next[key] = s;
      b.s = s;
    });
    props.setProperty('seen', JSON.stringify(next));
  } finally {
    lock.releaseLock();
  }
}

function hash_(s) {
  const d = Utilities.computeDigest(Utilities.DigestAlgorithm.MD5, s, Utilities.Charset.UTF_8);
  return Utilities.base64EncodeWebSafe(d).slice(0, 10);
}
