import os
import threading
import time
import uuid
from datetime import datetime
from flask import Flask, jsonify, render_template_string, request

from siam_codex_engine import (
    CLIENT_VERSION,
    CLIENT_VERSION_CODE,
    DEFAULT_BIO,
    LOGIN_HOST,
    OUTPUT_FOLDER,
    RELEASE_VERSION,
    create_one_account,
    generate_batch,
    generate_stylish_name,
    get_engine_stats,
    start_background_harvester,
)

app = Flask(__name__)

ADMIN_KEY = os.environ.get("ADMIN_KEY", "Xxmahdi")
JOBS_LOCK = threading.Lock()
JOBS = {}
RECENT_ACCOUNTS = []

HTML_TEMPLATE = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>SIAM CODEX · لوحة التوليد و MajorLogin</title>
<style>
  :root {
    --bg: #070b14;
    --card: #0e1626;
    --line: #1e2d4a;
    --txt: #e6eefc;
    --mut: #8da2c4;
    --cyn: #00e5ff;
    --grn: #00e676;
    --gld: #ffca28;
    --red: #ff5252;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: system-ui, -apple-system, sans-serif;
    background: radial-gradient(circle at top, #11203d 0%, var(--bg) 60%);
    color: var(--txt);
    padding: 20px;
  }
  .wrap { max-width: 1050px; margin: 0 auto; }
  .top {
    display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center;
    gap: 12px; background: var(--card); border: 1px solid var(--line);
    border-radius: 14px; padding: 16px 20px; margin-bottom: 18px;
  }
  .title { font-size: 20px; font-weight: 800; color: var(--cyn); }
  .sub { font-size: 12px; color: var(--mut); margin-top: 4px; }
  .badges { display: flex; flex-wrap: wrap; gap: 8px; }
  .badge {
    background: #13213a; border: 1px solid var(--line); border-radius: 999px;
    padding: 5px 12px; font-size: 12px; color: var(--grn); font-weight: 700;
  }
  .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(310px, 1fr)); gap: 16px; }
  .card {
    background: var(--card); border: 1px solid var(--line); border-radius: 14px; padding: 18px;
  }
  h3 { margin: 0 0 12px; font-size: 15px; color: var(--gld); }
  label { display: block; font-size: 12px; color: var(--mut); margin-bottom: 5px; }
  input, select, textarea, button {
    width: 100%; padding: 10px 12px; border-radius: 10px; border: 1px solid var(--line);
    background: #080d18; color: var(--txt); font-size: 14px; margin-bottom: 12px;
    font-family: inherit;
  }
  textarea { min-height: 68px; resize: vertical; }
  .chk-row {
    display: flex; align-items: center; gap: 8px; margin-bottom: 12px; font-size: 13px; color: var(--txt);
  }
  .chk-row input[type="checkbox"] {
    width: auto; margin: 0; transform: scale(1.15);
  }
  button {
    cursor: pointer; font-weight: 800; border: none;
    background: linear-gradient(90deg, #00b8d4, #00e676); color: #051018;
  }
  button.sec { background: #162542; color: var(--txt); border: 1px solid var(--line); }
  pre {
    background: #060911; border: 1px solid var(--line); border-radius: 10px;
    padding: 12px; font-size: 12px; color: #b8f5cd; overflow-x: auto; max-height: 340px;
    direction: ltr; text-align: left;
  }
  .acc-item {
    border: 1px solid var(--line); border-radius: 10px; padding: 10px 12px;
    margin-bottom: 10px; background: #09101e; font-size: 13px;
  }
  .tag {
    display: inline-block; padding: 2px 8px; border-radius: 6px; font-size: 11px;
    font-weight: 700; margin-left: 6px; background: #143327; color: var(--grn);
  }
  .tag.rare { background: #3a2d0b; color: var(--gld); }
  .tag.off { background: #2d141c; color: var(--red); }
</style>
</head>
<body>
<div class="wrap">
  <div class="top">
    <div>
      <div class="title">SIAM CODEX ENGINE · {{ release_ver }} ({{ client_ver }})</div>
      <div class="sub">Host: {{ login_host }} · Build: {{ ver_code }} · Folder: {{ out_dir }}</div>
    </div>
    <div class="badges" id="statsBadges">جاري تحميل الإحصائيات...</div>
  </div>

  <div class="grid">
    <div class="card">
      <h3>توليد حسابات جديدة (MajorRegister + MajorLogin + Bio/Banner)</h3>
      <label>السيرفر (Region)</label>
      <select id="region">
        <option value="BD">BD</option>
        <option value="IND">IND</option>
      </select>

      <label>بادئة الاسم (اختياري - يولّد اسم مزخرف تلقائياً)</label>
      <input id="prefix" type="text" placeholder="مثال: SIAM أو اتركه فارغاً" />

      <label>البايو (اختياري - يدعم عدة أسطر)</label>
      <textarea id="bio" placeholder="اكتب البايو هنا...">{{ default_bio }}</textarea>

      <label class="chk-row">
        <input id="setBanner" type="checkbox" checked />
        <span>تطبيق البانر / الصورة وتهيئة الشخصية تلقائياً</span>
      </label>

      <label>العدد المطلوب (1 - 25)</label>
      <input id="count" type="number" min="1" max="25" value="1" />

      <button onclick="startGen()">بدء التوليد وربط MajorLogin</button>
      <button class="sec" onclick="previewName()">معاينة اسم مزخرف عشوائي</button>
    </div>

    <div class="card">
      <h3>حالة المهام والاستجابة المباشرة</h3>
      <label>رقم المهمة (Job ID)</label>
      <input id="jobId" type="text" placeholder="يظهر تلقائياً عند بدء التوليد" />
      <button class="sec" onclick="checkJob()">تحديث حالة المهمة</button>
      <pre id="outBox">جاهز للتنفيذ...</pre>
    </div>
  </div>

  <div class="card" style="margin-top: 16px;">
    <h3>آخر الحسابات المولّدة</h3>
    <div id="recentBox">لا توجد حسابات مولّدة في هذه الجلسة بعد.</div>
  </div>
</div>

<script>
const KEY = {{ admin_key_json }};

async function refreshStats() {
  try {
    const r = await fetch(`/api/engine/stats?key=${encodeURIComponent(KEY)}`);
    const d = await r.json();
    document.getElementById("statsBadges").innerHTML = `
      <span class="badge">Pool: ${d.total_pool}</span>
      <span class="badge">Working: ${d.working_proxies}</span>
      <span class="badge">PyCrypto: ${d.has_pycrypto ? "ON" : "FALLBACK"}</span>
    `;
  } catch (e) {}
}

async function previewName() {
  const prefix = document.getElementById("prefix").value;
  const r = await fetch(`/api/name/preview?key=${encodeURIComponent(KEY)}&prefix=${encodeURIComponent(prefix)}`);
  const d = await r.json();
  document.getElementById("outBox").textContent = JSON.stringify(d, null, 2);
}

async function startGen() {
  const payload = {
    region: document.getElementById("region").value,
    prefix: document.getElementById("prefix").value,
    bio: document.getElementById("bio").value,
    set_banner: document.getElementById("setBanner").checked,
    count: Number(document.getElementById("count").value || 1)
  };
  const r = await fetch(`/api/generate/start?key=${encodeURIComponent(KEY)}`, {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(payload)
  });
  const d = await r.json();
  if (d.job_id) document.getElementById("jobId").value = d.job_id;
  document.getElementById("outBox").textContent = JSON.stringify(d, null, 2);
  if (d.job_id) setTimeout(checkJob, 1200);
}

async function checkJob() {
  const jid = document.getElementById("jobId").value.trim();
  if (!jid) return;
  const r = await fetch(`/api/generate/status/${encodeURIComponent(jid)}?key=${encodeURIComponent(KEY)}`);
  const d = await r.json();
  document.getElementById("outBox").textContent = JSON.stringify(d, null, 2);
  await loadRecent();
  await refreshStats();
  if (d.status === "running") setTimeout(checkJob, 2000);
}

async function loadRecent() {
  const r = await fetch(`/api/accounts/recent?key=${encodeURIComponent(KEY)}`);
  const d = await r.json();
  const box = document.getElementById("recentBox");
  if (!d.accounts || !d.accounts.length) return;
  box.innerHTML = d.accounts.map(a => `
    <div class="acc-item">
      <strong>${a.nickname}</strong>
      <span class="tag">${a.server}</span>
      ${a.activated ? `<span class="tag">ACTIVATED</span>` : ""}
      ${a.bio_updated ? `<span class="tag">BIO OK</span>` : `<span class="tag off">BIO NO</span>`}
      ${a.banner_updated ? `<span class="tag">BANNER OK</span>` : `<span class="tag off">BANNER NO</span>`}
      ${a.is_rare ? `<span class="tag rare">RARE</span>` : ""}
      <div style="margin-top:6px;direction:ltr;text-align:left;font-family:monospace;">
        GameUID: ${a.game_uid} | Combo: ${a.login_uid}:${a.password}
      </div>
    </div>
  `).join("");
}

refreshStats();
loadRecent();
setInterval(refreshStats, 10000);
</script>
</body>
</html>
"""


def _authorized() -> bool:
    provided = (
        request.args.get("key")
        or request.headers.get("X-Admin-Key")
        or (request.get_json(silent=True) or {}).get("key")
        or ""
    )
    return provided == ADMIN_KEY


def _record_recent(acc: dict):
    with JOBS_LOCK:
        RECENT_ACCOUNTS.insert(0, acc)
        del RECENT_ACCOUNTS[50:]


@app.before_request
def _boot_harvester():
    start_background_harvester()


@app.get("/")
@app.get("/admin_panel")
def admin_panel():
    if not _authorized():
        return jsonify({"ok": False, "error": "unauthorized"}), 401
    return render_template_string(
        HTML_TEMPLATE,
        release_ver=RELEASE_VERSION,
        client_ver=CLIENT_VERSION,
        ver_code=CLIENT_VERSION_CODE,
        login_host=LOGIN_HOST,
        out_dir=OUTPUT_FOLDER,
        default_bio=DEFAULT_BIO,
        admin_key_json=repr(ADMIN_KEY),
    )


@app.get("/api/engine/stats")
def api_engine_stats():
    if not _authorized():
        return jsonify({"ok": False, "error": "unauthorized"}), 401
    return jsonify({"ok": True, **get_engine_stats()})


@app.get("/api/name/preview")
def api_name_preview():
    if not _authorized():
        return jsonify({"ok": False, "error": "unauthorized"}), 401
    prefix = request.args.get("prefix", "")
    return jsonify({"ok": True, "name": generate_stylish_name(prefix)})


@app.get("/api/accounts/recent")
def api_recent_accounts():
    if not _authorized():
        return jsonify({"ok": False, "error": "unauthorized"}), 401
    with JOBS_LOCK:
        items = list(RECENT_ACCOUNTS)
    return jsonify({"ok": True, "count": len(items), "accounts": items})


@app.post("/api/generate/single")
def api_generate_single():
    if not _authorized():
        return jsonify({"ok": False, "error": "unauthorized"}), 401
    body = request.get_json(silent=True) or {}
    region = body.get("region", "BD")
    prefix = body.get("prefix", "")
    bio = body.get("bio", DEFAULT_BIO)
    set_banner = bool(body.get("set_banner", True))
    acc = create_one_account(custom_name=prefix, region=region, bio_text=bio, set_banner=set_banner)
    if not acc:
        return jsonify({"ok": False, "error": "generation_timeout"}), 504
    _record_recent(acc)
    return jsonify({"ok": True, "account": acc})


@app.post("/api/generate/start")
def api_generate_start():
    if not _authorized():
        return jsonify({"ok": False, "error": "unauthorized"}), 401
    body = request.get_json(silent=True) or {}
    region = "IND" if str(body.get("region", "BD")).strip().upper() == "IND" else "BD"
    prefix = str(body.get("prefix", "") or "")
    bio = str(body.get("bio", DEFAULT_BIO) if body.get("bio") is not None else "")
    set_banner = bool(body.get("set_banner", True))
    count = max(1, min(int(body.get("count", 1) or 1), 25))
    workers = max(1, min(int(body.get("max_workers", 15) or 15), 50))

    job_id = uuid.uuid4().hex[:12]
    job = {
        "job_id": job_id,
        "status": "running",
        "region": region,
        "prefix": prefix,
        "bio": bio,
        "set_banner": set_banner,
        "target_count": count,
        "created_count": 0,
        "last_step": "queued",
        "last_detail": "بدء المهمة في الخلفية",
        "accounts": [],
        "started_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "finished_at": None,
    }
    with JOBS_LOCK:
        JOBS[job_id] = job

    def _on_progress(retry_num, step, detail, elapsed):
        with JOBS_LOCK:
            if job_id in JOBS:
                JOBS[job_id]["last_step"] = step
                JOBS[job_id]["last_detail"] = f"{detail} ({elapsed}s)"

    def _on_account(acc):
        _record_recent(acc)
        with JOBS_LOCK:
            if job_id in JOBS:
                JOBS[job_id]["accounts"].append(acc)
                JOBS[job_id]["created_count"] = len(JOBS[job_id]["accounts"])

    def _runner():
        t0 = time.monotonic()
        try:
            generate_batch(
                count=count,
                custom_name=prefix,
                region=region,
                bio_text=bio,
                set_banner=set_banner,
                max_workers=workers,
                on_account=_on_account,
                on_progress=_on_progress,
            )
        finally:
            with JOBS_LOCK:
                if job_id in JOBS:
                    JOBS[job_id]["status"] = "completed"
                    JOBS[job_id]["elapsed_sec"] = round(time.monotonic() - t0, 2)
                    JOBS[job_id]["finished_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    threading.Thread(target=_runner, daemon=True).start()
    return jsonify({"ok": True, "job_id": job_id, "status": "running", "target_count": count, "region": region})


@app.get("/api/generate/status/<job_id>")
def api_generate_status(job_id):
    if not _authorized():
        return jsonify({"ok": False, "error": "unauthorized"}), 401
    with JOBS_LOCK:
        job = JOBS.get(job_id)
    if not job:
        return jsonify({"ok": False, "error": "job_not_found"}), 404
    return jsonify({"ok": True, **job})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, threaded=True)
