# -*- coding: utf-8 -*-
# ==============================================================================
#  Xxmahdipy ALL-IN-ONE ACCOUNT GENERATOR WEB PLATFORM (BD / IND / ME)
#  Brand: Xxmahdipy | Admin Panel: /admin_panel?key=Xxmahdi
# ==============================================================================

import os
import re
import json
import hmac
import time
import uuid
import base64
import random
import hashlib
import sqlite3
import threading
import warnings
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor

import requests
import urllib3
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from flask import Flask, request, jsonify, render_template_string, Response

try:
    from google_play_scraper import app as play_scraper
except Exception:
    play_scraper = None

urllib3.disable_warnings()
warnings.filterwarnings("ignore")

# ═══════════════════════════════════════════════════════════════
#  BRANDING, CONFIG & SERVER DEFINITIONS (Xxmahdipy)
# ═══════════════════════════════════════════════════════════════
BRAND_NAME = "Xxmahdipy"
ADMIN_KEY = os.environ.get("ADMIN_KEY", "Xxmahdi")
DEFAULT_REGION = "BD"
DEFAULT_BIO = "هلا مهدي\nكيف الحال"

FALLBACK_API_BASE = "https://100067.connect.garena.com"
FALLBACK_MAJOR_BASE = "https://loginbp.ppmainecoonghj.com"
FALLBACK_RELEASE_VERSION = "OB55"
FALLBACK_APP_VER = {
    "BD": "1.132.21",
    "IND": "1.134.21",
    "ME": "1.132.21",
}
API_HEX_KEY = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"

CLIENT_BASE_FALLBACK = {
    "BD": "https://clientbp.ppmainecoonghj.com",
    "IND": "https://client.ind.freefiremobile.com",
    "ME": "https://clientbp.ppmainecoonghj.com",
}

AES_KEY = bytes([89, 103, 38, 116, 99, 37, 68, 69, 117, 104, 54, 37, 90, 99, 94, 56])
AES_IV = bytes([54, 111, 121, 90, 68, 114, 50, 50, 69, 51, 121, 99, 104, 106, 77, 37])

REGION_LANG = {
    "BD": "bn",
    "IND": "hi",
    "ME": "ar",
    "PK": "ur",
    "SG": "en",
    "ID": "id",
    "CIS": "ru",
    "TH": "th",
    "EU": "en",
    "US": "en",
    "SAC": "es",
    "VN": "vi",
    "TW": "zh",
    "BR": "pt",
}
REGION_ALIASES = {
    "BD": ["BD"],
    "IND": ["IND", "IN"],
    "ME": ["ME"],
}

_CLEAN_TAGS = [
    "・", "٭", "ッ", "么", "シ", "乡", "气", "々",
    "⁰", "¹", "²", "³", "⁴", "⁵", "⁶", "⁷", "⁸", "⁹",
    "ᵃ", "ᵉ", "ⁱ", "ᵒ", "ᵘ", "ˣ",
]

SKILL_HOMER = 5506
CLAIM_AVATAR_PAYLOAD = bytes.fromhex("27 D2 78 C5 57 91 4A 29 99 12 90 FC 2D C8 F6 D2")
CHOOSE_PIC_PAYLOAD = bytes.fromhex("9B B7 A3 17 CD 23 52 54 FE D7 1E C2 EB A1 E7 18")

DEVICES = [
    ("SM-S918B", "Jio", "Adreno 740"),
    ("SM-S908B", "Airtel", "Adreno 730"),
    ("OnePlus 11", "Airtel", "Adreno 740"),
    ("Xiaomi 13 Pro", "Grameenphone", "Adreno 660"),
    ("Pixel 7 Pro", "Robi", "Mali-G78"),
    ("Nothing Phone 2", "Airtel", "Adreno 730"),
]

DEVICE_NAMES = [
    "samsung SM-S918B",
    "samsung SM-S908B",
    "OnePlus CPH2449",
    "Xiaomi 2210132G",
    "Google Pixel 7 Pro",
    "Nothing A065",
]

ANDROID_OS_VERSIONS = [
    "Android OS 11 / API-30 (RP1A.200720.012)",
    "Android OS 12 / API-31 (SP1A.210812.016)",
    "Android OS 13 / API-33 (TP1A.220624.014)",
    "Android OS 14 / API-34 (UP1A.231005.007)",
    "Android OS 15 / API-35 (AP3A.240905.015.A2)",
]

COOKIES = [
    "datadome=y23Z3X17pgkMHEt5zY8dqxC6BIf7WJMgC0RXNbqifHT7t9zajKe_hegFb1Ie9_7JixXpz7FRGVodOn~mWPk_NrqIIhUOXDYqKOahzoRQcyEy77GWEMcdA9_MqPJeM5qv",
    "datadome=oYpIhVco_RFvLHe_T9KFd5wuY0gcQuNfrlt4rHJY5QOkwv4TGt8gPMK32MbHuBdzJyfXnXlfzNZT_2tHr2kys8AMYT2~T71QP1S78_7Pdx4JLOXdSrflPT6cOX2vsyJh",
]

_XOR_KEYSTREAM = bytes([
    0x30, 0x30, 0x30, 0x32, 0x30, 0x31, 0x37, 0x30,
    0x30, 0x30, 0x30, 0x30, 0x32, 0x30, 0x31, 0x37,
    0x30, 0x30, 0x30, 0x30, 0x30, 0x32, 0x30, 0x31,
    0x37, 0x30, 0x30, 0x30, 0x30, 0x30, 0x32, 0x30,
])

FIELD_22 = bytes.fromhex(
    "4747524501010100620200001052aa0d669c6a368f08338060d2ee0690053af84a41edcd3558556ec10f24f4"
    "6c93ac64ca41a16732c46a2cb071246a79b8929032f9e1b6f4ef331bd53cabf29b09b97349a46e9863c0314e"
    "1a0d80819fef8aabf03876b3d037db354a7ccb5c1bce96411fb3753f6f50e44c69c4ed617fa30efb8ffc0517"
    "ff2f636739be1f304d999cfd6fd48bf69454199794c3dc88f55a4bdbd66534d5a061359cdfd1fb680cd37918"
    "df9fdb3cf7d80067b0a3506c90063cf62b2ccec11e23913a2fd7c4ef091331967bb518a5ad1e551146b90821"
    "be800883abadde39d6c80a5d798611466c748f075481806c5842ce45e6bd4e3368ec08fe2ec41ceb880cd862"
    "49eb71693f79f0bccf9e590c3fae12519fe08c7a1905d0927690109e0df28574bb14847225db1a59230e6662"
    "ed7730e15ff9a6c815cb41b420edeada735a4b03e181037c37c2c850257311df2f07b0a56e759372cbd0268e"
    "3f13a292ee4373e38ab5096e0342a5e0d7fec6da2bbc265d74baadd2b24ee4f74862f82c21d6694bac53f8ce"
    "80312a30068a6276a641c19b11d0305c6fe2f531ac7de578b29f543697f5c73663e6f23aa15277b6122dcd4d"
    "4171e38f9ac0b173f39c58416a16c5c1f4a35acd065ce78f449cf538a249339e763272d458e4ed86c976591a"
    "9c066b3a37111e44091eb6b5a795249f3e5145db022a6055f2cc675936391312f688f89627845df222a91156"
    "555225be36f9714a0ba50246d0f003bda3c9c1292ab73b4f79635ddd023218eda93a302d79e023404c143965"
    "44a930b98ed54771aca7fec10d095587685b473e81a9619764fad9256529dcd6e911f4f4629612287d4ee3ec"
    "5389f6ec4ec020b0e2aac017232a9197be9e46239ce690fe5d4872b2e98e651510c971667f3aca8b59f3e9d5"
    "0e43"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ACC_TXT_FILE = os.path.join(BASE_DIR, "acc.txt")
PROXIES_FILE = os.path.join(BASE_DIR, "proxies.txt")
DB_FILE = os.path.join(BASE_DIR, "xxmahdipy_panel.db")

_tl = threading.local()
_reg_gate_lock = threading.Lock()
_db_lock = threading.Lock()
_last_reg_ts = 0.0
REGISTER_INTERVAL = 0.15


# ═══════════════════════════════════════════════════════════════
#  DATABASE & KEY / LICENSE MANAGEMENT ENGINE
# ═══════════════════════════════════════════════════════════════
def get_client_ip() -> str:
    xff = request.headers.get("X-Forwarded-For", "")
    if xff:
        return xff.split(",")[0].strip()
    xri = request.headers.get("X-Real-IP", "")
    if xri:
        return xri.strip()
    return request.remote_addr or "127.0.0.1"


def init_db():
    with _db_lock:
        conn = sqlite3.connect(DB_FILE, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS access_keys (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                allowed_ips_limit INTEGER NOT NULL DEFAULT 1,
                max_accounts_per_ip INTEGER NOT NULL DEFAULT 5,
                max_total_ips INTEGER NOT NULL DEFAULT 1,
                expires_at REAL NOT NULL,
                created_at TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1,
                note TEXT DEFAULT ''
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS key_ip_usage (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                key_code TEXT NOT NULL,
                ip_address TEXT NOT NULL,
                accounts_generated INTEGER NOT NULL DEFAULT 0,
                first_seen TEXT NOT NULL,
                last_seen TEXT NOT NULL,
                UNIQUE(key_code, ip_address)
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS generated_accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                key_code TEXT NOT NULL,
                ip_address TEXT NOT NULL,
                uid TEXT NOT NULL,
                password TEXT NOT NULL,
                account_id TEXT NOT NULL,
                name TEXT NOT NULL,
                region TEXT NOT NULL,
                bio TEXT NOT NULL,
                homer TEXT NOT NULL,
                avatar TEXT NOT NULL,
                bio_status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS banned_ips (
                ip_address TEXT PRIMARY KEY,
                reason TEXT DEFAULT 'Blocked by Xxmahdipy Admin',
                banned_at TEXT NOT NULL
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS system_settings (
                key_name TEXT PRIMARY KEY,
                key_value TEXT NOT NULL
            )
        """)

        defaults = {
            "maintenance_mode": "0",
            "allow_registration": "1",
            "default_threads": "4",
            "register_interval": "0.15",
            "welcome_banner": "مرحباً بك في منصة Xxmahdipy الأسطورية لتوليد الحسابات",
            "custom_announcement": "النظام يعمل بكفاءة عالية — ضع رمز التفعيل الخاص بك للبدء."
        }
        for k, v in defaults.items():
            cur.execute("INSERT OR IGNORE INTO system_settings (key_name, key_value) VALUES (?, ?)", (k, v))

        cur.execute("""
            CREATE TABLE IF NOT EXISTS activity_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_type TEXT NOT NULL,
                ip_address TEXT NOT NULL,
                key_code TEXT DEFAULT '',
                details TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        conn.commit()
        conn.close()


def log_activity(event_type: str, ip_address: str, details: str, key_code: str = ""):
    try:
        with _db_lock:
            conn = sqlite3.connect(DB_FILE, check_same_thread=False)
            conn.execute(
                "INSERT INTO activity_logs (event_type, ip_address, key_code, details, created_at) VALUES (?, ?, ?, ?, ?)",
                (event_type, ip_address, key_code, details, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            )
            conn.commit()
            conn.close()
    except Exception:
        pass


def get_settings() -> dict:
    with _db_lock:
        conn = sqlite3.connect(DB_FILE, check_same_thread=False)
        rows = conn.execute("SELECT key_name, key_value FROM system_settings").fetchall()
        conn.close()
    return {r[0]: r[1] for r in rows}


def update_setting(key_name: str, key_value: str):
    with _db_lock:
        conn = sqlite3.connect(DB_FILE, check_same_thread=False)
        conn.execute(
            "INSERT INTO system_settings (key_name, key_value) VALUES (?, ?) ON CONFLICT(key_name) DO UPDATE SET key_value=excluded.key_value",
            (key_name, str(key_value)),
        )
        conn.commit()
        conn.close()


def validate_key_for_generation(code: str, ip_address: str, requested_count: int):
    code = (code or "").strip()
    if not code:
        return False, "يرجى إدخال الرمز المخصص أولاً.", None

    now_ts = time.time()
    with _db_lock:
        conn = sqlite3.connect(DB_FILE, check_same_thread=False)
        conn.row_factory = sqlite3.Row

        banned = conn.execute("SELECT * FROM banned_ips WHERE ip_address = ?", (ip_address,)).fetchone()
        if banned:
            conn.close()
            return False, f"عنوان IP ({ip_address}) محظور من استخدام المنصة.", None

        key_row = conn.execute("SELECT * FROM access_keys WHERE code = ?", (code,)).fetchone()
        if not key_row:
            conn.close()
            return False, "الرمز المدخل غير موجود أو غير صحيح.", None

        if not key_row["is_active"]:
            conn.close()
            return False, "هذا الرمز معطّل حالياً من قِبل الإدارة.", None

        if now_ts > float(key_row["expires_at"]):
            conn.close()
            return False, "انتهت صلاحية هذا الرمز (انتهت عدد الأيام المحددة).", None

        used_ips_rows = conn.execute("SELECT * FROM key_ip_usage WHERE key_code = ?", (code,)).fetchall()
        used_ips_map = {r["ip_address"]: r for r in used_ips_rows}

        ip_in_list = ip_address in used_ips_map
        distinct_ips_count = len(used_ips_map)

        max_total_ips = int(key_row["max_total_ips"])
        allowed_ips_limit = int(key_row["allowed_ips_limit"])
        effective_ip_cap = min(max_total_ips, allowed_ips_limit) if allowed_ips_limit > 0 else max_total_ips

        if not ip_in_list and distinct_ips_count >= effective_ip_cap:
            conn.close()
            return (
                False,
                f"تم الوصول إلى الحد الأقصى لاستخدام المفتاح ({effective_ip_cap} أجهزة/IP مسموحة لهذا الرمز).",
                None,
            )

        current_ip_acc = int(used_ips_map[ip_address]["accounts_generated"]) if ip_in_list else 0
        max_per_ip = int(key_row["max_accounts_per_ip"])
        remaining_for_ip = max_per_ip - current_ip_acc

        if remaining_for_ip <= 0:
            conn.close()
            return (
                False,
                f"لقد استنفدت الحد الأقصى للحسابات المسموحة لهذا الـ IP ({max_per_ip} حسابات).",
                None,
            )

        if requested_count > remaining_for_ip:
            conn.close()
            return (
                False,
                f"الحد المتبقي لهذا الـ IP هو ({remaining_for_ip}) حساب فقط من أصل ({max_per_ip}). قلل العدد المطلوب.",
                None,
            )

        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if not ip_in_list:
            conn.execute(
                "INSERT INTO key_ip_usage (key_code, ip_address, accounts_generated, first_seen, last_seen) VALUES (?, ?, 0, ?, ?)",
                (code, ip_address, now_str, now_str),
            )
            conn.commit()

        info = {
            "code": key_row["code"],
            "allowed_ips_limit": allowed_ips_limit,
            "max_accounts_per_ip": max_per_ip,
            "max_total_ips": max_total_ips,
            "remaining_for_ip": remaining_for_ip,
            "used_ips_count": len(used_ips_map) + (0 if ip_in_list else 1),
            "expires_at_str": datetime.fromtimestamp(float(key_row["expires_at"])).strftime("%Y-%m-%d %H:%M"),
        }
        conn.close()
        return True, "الرمز صالح وجاهز للتوليد.", info


def record_generated_account(code: str, ip_address: str, acc: dict):
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with _db_lock:
        conn = sqlite3.connect(DB_FILE, check_same_thread=False)
        conn.execute(
            """
            INSERT INTO key_ip_usage (key_code, ip_address, accounts_generated, first_seen, last_seen)
            VALUES (?, ?, 1, ?, ?)
            ON CONFLICT(key_code, ip_address) DO UPDATE SET
                accounts_generated = accounts_generated + 1,
                last_seen = excluded.last_seen
            """,
            (code, ip_address, now_str, now_str),
        )
        conn.execute(
            """
            INSERT INTO generated_accounts
            (key_code, ip_address, uid, password, account_id, name, region, bio, homer, avatar, bio_status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                code,
                ip_address,
                acc["uid"],
                acc["password"],
                acc["account_id"],
                acc["name"],
                acc["region"],
                acc["bio"],
                acc["homer"],
                acc["avatar"],
                acc["bio_status"],
                acc["date_created"],
            ),
        )
        conn.commit()
        conn.close()


def save_to_acc_txt_append_or_sync():
    with _db_lock:
        conn = sqlite3.connect(DB_FILE, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM generated_accounts ORDER BY id ASC").fetchall()
        conn.close()
    lines = []
    for idx, r in enumerate(rows, start=1):
        bio_one_line = (r["bio"] or "").replace("\n", " / ")
        lines.append(
            f"[{idx}] UID: {r['uid']} | PASS: {r['password']} | NAME: {r['name']} "
            f"| REGION: {r['region']} | HOMER: {r['homer']} "
            f"| AVATAR: {r['avatar']} | BIO: {bio_one_line} | KEY: {r['key_code']}"
        )
    with open(ACC_TXT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + ("\n" if lines else ""))


# ═══════════════════════════════════════════════════════════════
#  CORE PROTOCOL, VERSION & ACCOUNT CREATION ENGINE
# ═══════════════════════════════════════════════════════════════
def _host_of(url: str) -> str:
    return url.replace("https://", "").replace("http://", "").split("/")[0]


def _wait_reg_slot():
    global _last_reg_ts
    st = get_settings()
    try:
        interval = float(st.get("register_interval", REGISTER_INTERVAL))
    except Exception:
        interval = REGISTER_INTERVAL
    while True:
        with _reg_gate_lock:
            now = time.time()
            wait = interval - (now - _last_reg_ts)
            if wait <= 0:
                _last_reg_ts = now
                return
        time.sleep(min(wait, 0.1))


def _format_resp(raw: bytes) -> str:
    if not raw:
        return "<empty>"
    if len(raw) % 16 == 0:
        try:
            dec = unpad(AES.new(AES_KEY, AES.MODE_CBC, AES_IV).decrypt(raw), 16)
            txt = dec.decode("utf-8", errors="ignore").strip()
            if txt and txt.isprintable():
                return txt
        except Exception:
            pass
    txt = raw.decode("utf-8", errors="ignore").strip()
    if txt and sum(c.isprintable() for c in txt) >= len(txt) * 0.7:
        return txt
    return f"hex={raw.hex()[:80]}"


def _get_playstore_version(region="BD") -> str:
    pkg = "com.garena.game.ffi" if str(region).upper() in ("IND", "IN") else "com.dts.freefireth"
    if play_scraper:
        for p in (pkg, "com.dts.freefireth"):
            try:
                av = play_scraper(p).get("version")
                if av:
                    return str(av).strip()
            except Exception:
                pass
    try:
        r = requests.get(
            f"https://play.google.com/store/apps/details?id={pkg}&hl=en&gl=US",
            headers={"User-Agent": "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36"},
            timeout=5,
            verify=False,
        )
        if r.status_code == 200:
            vers = re.findall(r"\b(1\.\d{1,3}\.\d{1,3})\b", r.text)
            real = [v for v in vers if v != "1.000.000"]
            if real:
                return real[-1]
    except Exception:
        pass
    return FALLBACK_APP_VER.get(str(region).upper(), "1.132.21")


def check_version(region="BD"):
    reg_up = str(region or DEFAULT_REGION).upper()
    appv = _get_playstore_version(reg_up)
    aliases = REGION_ALIASES.get(reg_up, [reg_up])

    for reg_code in aliases:
        lang = REGION_LANG.get(reg_code, "en")
        ver_try = appv
        for _ in range(2):
            urls = [
                f"https://version.ggwhitehawk.com/live/ver.php?version={ver_try}&lang={lang}"
                f"&device=android&channel=android&appstore=googleplay&region={reg_code}"
                f"&whitelist_version=1.3.0&whitelist_sp_version=1.0.0",
                f"https://version.ggwhitehawk.com/live/ver.php?version={ver_try}&lang=en"
                f"&device=android&channel=android&appstore=googleplay&region=ID"
                f"&whitelist_version=1.3.0&whitelist_sp_version=1.0.0",
            ]
            next_ver = None
            for url in urls:
                try:
                    r = requests.get(url, timeout=6, verify=False)
                    if r.status_code != 200:
                        continue
                    j = r.json()
                    if j.get("remote_version"):
                        next_ver = str(j["remote_version"]).strip()
                    su = (j.get("server_url") or "").strip().rstrip("/")
                    if not su:
                        continue
                    if not su.startswith(("http://", "https://")):
                        su = "https://" + su
                    rel = str(j.get("latest_release_version") or FALLBACK_RELEASE_VERSION).strip()
                    rv = str(j.get("remote_version") or ver_try).strip()
                    gops = [u.strip().rstrip("/") for u in j.get("gop_url", "").split(";") if u.strip()]
                    gop1 = gops[0] if gops else FALLBACK_API_BASE
                    if not gop1.startswith(("http://", "https://")):
                        gop1 = "https://" + gop1
                    return {
                        "release_version": rel,
                        "client_version": rv,
                        "app_version": appv,
                        "major_base": su,
                        "api_base": gop1,
                        "live": True,
                    }
                except Exception:
                    pass
            if next_ver and next_ver != ver_try:
                ver_try = next_ver
            else:
                break

    return {
        "release_version": FALLBACK_RELEASE_VERSION,
        "client_version": appv,
        "app_version": appv,
        "major_base": CLIENT_BASE_FALLBACK.get(reg_up, FALLBACK_MAJOR_BASE),
        "api_base": FALLBACK_API_BASE,
        "live": False,
    }


def _load_proxies():
    if not os.path.exists(PROXIES_FILE):
        return []
    plist = []
    try:
        with open(PROXIES_FILE, "r", encoding="utf-8") as f:
            for line in f:
                p = line.strip()
                if not p or p.startswith("#"):
                    continue
                if "://" not in p:
                    parts = p.split(":")
                    if len(parts) == 4:
                        ip_h, port_h, usr_h, pwd_h = parts
                        p = f"http://{usr_h}:{pwd_h}@{ip_h}:{port_h}"
                    else:
                        p = f"http://{p}"
                plist.append(p)
    except Exception:
        pass
    return plist


def _apply_random_proxy(s):
    plist = _load_proxies()
    if plist:
        px = random.choice(plist)
        s.proxies.clear()
        s.proxies.update({"http": px, "https": px})
    else:
        s.proxies.clear()


def _get_session(rotate_proxy: bool = False):
    s = getattr(_tl, "s", None)
    if s is None:
        s = requests.Session()
        s.verify = False
        ad = HTTPAdapter(
            max_retries=Retry(total=0, connect=0, read=0, status=0),
            pool_connections=20,
            pool_maxsize=40,
        )
        s.mount("https://", ad)
        s.mount("http://", ad)
        s.headers.update({"Connection": "Keep-Alive", "Accept-Encoding": "gzip, deflate"})
        _tl.s = s
        _apply_random_proxy(s)
    elif rotate_proxy:
        _apply_random_proxy(s)
    return s


def _sign(payload: str) -> str:
    return hmac.new(API_HEX_KEY.encode(), payload.encode(), hashlib.sha256).hexdigest()


def _encrypt(raw: bytes) -> bytes:
    return AES.new(AES_KEY, AES.MODE_CBC, AES_IV).encrypt(pad(raw, AES.block_size))


def _varint(n: int) -> bytes:
    if n < 0:
        return b""
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            b |= 0x80
        out.append(b)
        if not n:
            break
    return bytes(out)


def _proto(fields: dict) -> bytes:
    out = bytearray()
    for fn, v in fields.items():
        if isinstance(v, dict):
            if not v:
                continue
            nested = _proto(v)
            out.extend(_varint((fn << 3) | 2) + _varint(len(nested)) + nested)
        elif isinstance(v, int):
            out.extend(_varint((fn << 3) | 0) + _varint(v))
        elif isinstance(v, (str, bytes)):
            ev = v.encode() if isinstance(v, str) else v
            out.extend(_varint((fn << 3) | 2) + _varint(len(ev)) + ev)
    return bytes(out)


def _dec_varint(data, off):
    r = 0
    s = 0
    while off < len(data):
        b = data[off]
        r |= (b & 0x7F) << s
        off += 1
        if not (b & 0x80):
            return r, off
        s += 7
    return None, off


def _extract_raw_fields(data):
    r = {}
    off = 0
    n = len(data)
    while off < n:
        h, off = _dec_varint(data, off)
        if h is None:
            break
        fn, wt = h >> 3, h & 7
        if wt == 0:
            v, off = _dec_varint(data, off)
            if v is not None:
                r[fn] = v
        elif wt == 2:
            ln, off = _dec_varint(data, off)
            if ln is None or off + ln > n:
                break
            r[fn] = bytes(data[off:off + ln])
            off += ln
        elif wt == 1:
            off += 8
        elif wt == 5:
            off += 4
        else:
            break
    return r


def _dec_proto(data):
    out = {}
    off = 0
    while off < len(data):
        h, off = _dec_varint(data, off)
        if h is None:
            break
        fn, wt = h >> 3, h & 7
        if wt == 0:
            v, off = _dec_varint(data, off)
            if v is not None:
                out[fn] = v
        elif wt == 2:
            ln, off = _dec_varint(data, off)
            if ln is None or off + ln > len(data):
                break
            val = data[off:off + ln]
            off += ln
            try:
                s = val.decode("utf-8")
                out[fn] = s if s else val.hex()
            except UnicodeDecodeError:
                n = _dec_proto(val)
                out[fn] = n if n else val.hex()
        elif wt == 1:
            off += 8
        elif wt == 5:
            off += 4
        else:
            break
    return out


def _extract_major_login(ml_resp):
    if not ml_resp or len(ml_resp) <= 32:
        return None
    cands = [ml_resp[64:], ml_resp] if (len(ml_resp) > 64 and ml_resp[0] != 0x0A) else [ml_resp, ml_resp[64:]]
    for cand in cands:
        if not cand:
            continue
        rf = _extract_raw_fields(cand)
        jb = rf.get(8)
        if isinstance(jb, bytes) and len(jb) > 50:
            ub = rf.get(10)
            return {
                "account_id": rf.get(1) if isinstance(rf.get(1), int) else None,
                "jwt": jb.decode("utf-8", "ignore"),
                "url": ub.decode("utf-8", "ignore") if isinstance(ub, bytes) else None,
            }
    return None


def _major_register_result(raw: bytes):
    if not raw:
        return None
    if len(raw) % 16 == 0:
        try:
            dec = unpad(AES.new(AES_KEY, AES.MODE_CBC, AES_IV).decrypt(raw), 16)
            rf = _extract_raw_fields(dec)
            if 1 in rf and isinstance(rf[1], int):
                return rf[1]
        except Exception:
            pass
    rf = _extract_raw_fields(raw)
    return rf.get(1) if isinstance(rf.get(1), int) else None


def _build_clean_name(base_name: str, used_names: set, ascii_fallback: bool = False) -> str:
    clean = (base_name or BRAND_NAME).strip()
    if ascii_fallback:
        clean = re.sub(r"[^A-Za-z0-9_]", "", clean) or BRAND_NAME
        for _ in range(100):
            tag = random.choice(["x", "z", "v", "k", "m", "n"]) + random.choice(["a", "e", "i", "o", "u"])
            cand = f"{clean}_{tag}"
            if cand not in used_names:
                used_names.add(cand)
                return cand
        return f"{clean}_x"

    for _ in range(120):
        t1 = random.choice(_CLEAN_TAGS)
        t2 = random.choice(_CLEAN_TAGS) if random.random() < 0.45 else ""
        cand = f"{clean}{t1}{t2}"
        if cand not in used_names:
            used_names.add(cand)
            return cand

    fb = f"{clean}・{random.choice(_CLEAN_TAGS)}"
    used_names.add(fb)
    return fb


def _make_password(length: int = 32) -> str:
    alphabet = "0123456789ABCDEF"
    return "".join(random.choice(alphabet) for _ in range(length))


def _normalize_bio(bio_text: str) -> str:
    if not bio_text:
        return ""
    text = bio_text.replace("\\n", "\n").replace("\r\n", "\n").replace("\r", "\n")
    lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
    return "\n".join(lines)


def _field14(open_id: str) -> bytes:
    ob = open_id.encode("utf-8")
    return bytes(ob[i] ^ _XOR_KEYSTREAM[i % 32] for i in range(len(ob)))


def _decode_jwt_claims(jwt_token: str) -> dict:
    pb = jwt_token.split(".")[1]
    pb += "=" * ((4 - len(pb) % 4) % 4)
    return json.loads(base64.urlsafe_b64decode(pb))


def _random_public_ip(region: str = "BD") -> str:
    reg = str(region or DEFAULT_REGION).upper()
    if reg in ("IND", "IN"):
        a, b = random.choice([(27, 56), (27, 61), (49, 36), (106, 200), (157, 48), (223, 178)])
    elif reg == "ME":
        a, b = random.choice([(94, 96), (188, 247), (5, 36), (78, 93), (91, 74), (176, 16)])
    else:
        a, b = random.choice([(42, 0), (59, 152), (103, 108), (103, 230), (118, 179), (27, 147)])
    return f"{a}.{b}.{random.randint(1, 254)}.{random.randint(2, 253)}"


def _login_proto(open_id, access_token, lang, region, client_ver, device_name=None) -> bytes:
    reg = str(region or DEFAULT_REGION).upper()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    device_uuid = f"Google|{uuid.uuid4()}"
    ip = _random_public_ip(reg)
    chosen_device = device_name or random.choice(DEVICE_NAMES)
    chosen_os = random.choice(ANDROID_OS_VERSIONS)

    payload = {}
    if reg in ("IND", "IN"):
        payload.update({
            3: now_str, 4: "free fire", 5: 1, 7: client_ver,
            8: chosen_os, 9: "Handheld", 10: "WIFI", 11: "WIFI",
            12: 1610, 13: 720, 14: "272", 15: "ARM64 FP ASIMD AES | 5606 | 8",
            16: 7659, 17: "Adreno (TM) 610",
            18: "OpenGL ES 3.2 V@0615.98 (GIT@0c393b63cf, I94e2bd5684, 1746191168) (Date:05/02/25)",
            19: device_uuid, 20: ip, 21: lang, 22: str(open_id), 23: "4",
            24: "Handheld", 25: chosen_device, 26: "IND", 29: str(access_token),
            30: 1, 41: "WIFI", 42: "WIFI", 57: "7428b253defc164018c604a1ebbfebdf",
            60: 105308, 61: 71063, 62: 2425, 64: 71191, 65: 105308, 66: 71191, 67: 105308,
            73: 3,
            74: "/data/app/~~TLO6Vcw_gTgruDm7-RlXBw==/com.garena.game.ffi-xLdrCd1_-yHt8gZWu5hoYw==/lib/arm64",
            76: 3,
            77: "dd9d4c174e0472d34b7fd34bd5924bc9|/data/app/~~TLO6Vcw_gTgruDm7-RlXBw==/com.garena.game.ffi-xLdrCd1_-yHt8gZWu5hoYw==/base.apk",
            78: 3, 79: 2, 81: "64", 83: "2019121269", 86: "OpenGLES2",
            87: 4095, 88: 4, 92: 23280, 93: "android",
            94: "KqsHT0cG8J6T3KEYS5LdBYzcF7/3nDqu2jkhBqo5qOU5dHm1PoLlrhou3p5Rei7YKosANKYYDfUDguXUGUyDaZPlgPtHI8h/8YUY6YVDwfkg1fQf",
            95: 111207, 96: '{"cur_rate":[60,90,120],"support_etc2":false}', 97: 1, 99: "4", 100: "4",
            102: {}, 104: 35985, 105: 1,
            106: "https://dl-tata.freefireind.in/live/ABHotUpdates/|https://core-tata.freefireind.in/live/ABHotUpdates/|ac2c27398b1d5d95a4b6b6e04fa94066",
            107: "1.1686d744a88f55b9",
        })
    else:
        reg_code = "ME" if reg == "ME" else "BD"
        payload.update({
            3: now_str, 4: "free fire", 5: 1, 7: client_ver,
            8: chosen_os, 9: "Handheld", 10: "WIFI", 11: "WIFI",
            12: 1610, 13: 720, 14: "272", 15: "ARM64 FP ASIMD AES | 5606 | 8",
            16: 7659, 17: "Adreno (TM) 610",
            18: "OpenGL ES 3.2 V@0615.98 (GIT@0c393b63cf, I94e2bd5684, 1746191168) (Date:05/02/25)",
            19: device_uuid, 20: ip, 21: lang, 22: str(open_id), 23: "4",
            24: "Handheld", 25: chosen_device, 26: reg_code, 29: str(access_token),
            30: 1, 41: "WIFI", 42: "WIFI", 57: "7428b253defc164018c604a1ebbfebdf",
            60: 105308, 61: 71075, 62: 2425, 64: 71203, 65: 105308, 66: 71203, 67: 105308,
            73: 2,
            74: "/data/app/~~vedwAbbHwtiShSYZg7WYSg==/com.dts.freefireth-wUl0d9zHDdl9ByuesHW2xQ==/lib/arm64",
            76: 1,
            77: "b8e0cd5e295eee42f5860d3c86e483dd|/data/app/~~vedwAbbHwtiShSYZg7WYSg==/com.dts.freefireth-wUl0d9zHDdl9ByuesHW2xQ==/base.apk",
            78: 3, 79: 2, 81: "64", 83: "2019121229", 85: 3, 86: "OpenGLES2",
            87: 4095, 88: 4, 92: 10123, 93: "android",
            94: "KqsHT/JBfwCTDMrgzKaDGNvGCbzfv1uZ2UygUeRU+Tgdrz78N42mIyaTLaKXIJ2Wx1WsVrUvLhxBcq2OO0dMoVwxYeruFFxb/8ByahXQZzVgE5Vq",
            95: 111207, 96: '{"cur_rate":[60,90,120],"support_etc2":false}', 97: 1, 99: "4", 100: "4",
            102: bytes.fromhex("43014246555d055663"), 103: 1, 104: 49863, 105: 1,
            106: "https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|https://core-bs.ggpolarbear.com/live/ABHotUpdates/|ac2c27398b1d5d95a4b6b6e04fa94066",
            107: "1.7808b26c4b1c200c",
        })

    return _encrypt(_proto(payload))


def register_guest_only(region="BD", vc=None):
    reg = str(region or DEFAULT_REGION).upper()
    lang = REGION_LANG.get(reg, "en")
    session = _get_session(rotate_proxy=True)
    api_base = vc["api_base"]
    appv = vc["app_version"]

    try:
        dev_model, _, _ = random.choice(DEVICES)
        ua = f"GarenaMSDK/4.0.44({dev_model} ;Android 13;{lang};{reg};app {appv} 2019118047;)"
        password = _make_password(32)
        reg_body = json.dumps(
            {"app_id": 100067, "client_type": 2, "password": password, "source": 2},
            separators=(",", ":"),
        )
        rh = {
            "Host": _host_of(api_base),
            "User-Agent": ua,
            "Cookie": random.choice(COOKIES),
            "Accept": "application/json",
            "Content-Type": "application/json; charset=utf-8",
            "Authorization": f"Signature {_sign(reg_body)}",
        }
        _wait_reg_slot()
        r = session.post(f"{api_base}/api/v2/oauth/guest:register", headers=rh, data=reg_body, timeout=10)
        if r.status_code in (429, 503):
            time.sleep(1.5)
            return None
        if r.status_code != 200:
            return None
        j = r.json()
        if j.get("code") != 0:
            return None
        uid = str(j["data"]["uid"])
        return {"uid": uid, "password": password, "ua": ua, "cookie": rh["Cookie"]}
    except Exception:
        return None


def _apply_homer_avatar_bio(session, jwt_token: str, surl: str, rel_ver: str, bio_text: str):
    hdrs = {
        "Host": _host_of(surl),
        "authorization": f"Bearer {jwt_token}",
        "x-ga": "v1 1",
        "content-type": "application/x-www-form-urlencoded",
        "accept-encoding": "deflate, gzip",
        "releaseversion": str(rel_ver),
        "user-agent": "UnityPlayer/2022.3.47f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "accept": "*/*",
        "x-unity-version": "2022.3.47f1",
    }

    homer_ok = False
    avatar_ok = False
    bio_ok = False

    try:
        p1 = _encrypt(_proto({1: 1}))
        r1 = session.post(f"{surl}/GiveAccountNewbieRoles", headers=hdrs, data=p1, timeout=12)
        time.sleep(0.25)
        homer_fields = {
            1: {1: 102000037},
            2: {1: 102000037, 2: 50462976, 3: 414929892933512066, 4: 0},
            6: {1: {1: 1, 2: 102000037, 3: {1: 3, 2: SKILL_HOMER}, 6: "PRESET 1", 7: 1}},
            11: 1,
        }
        p2 = _encrypt(_proto(homer_fields))
        r2 = session.post(f"{surl}/SelectPresetLoadout", headers=hdrs, data=p2, timeout=12)
        homer_ok = (r1.status_code == 200 and r2.status_code == 200)
    except Exception:
        homer_ok = False

    try:
        ra1 = session.post(f"{surl}/ClaimAvatarProficiencyAward", headers=hdrs, data=CLAIM_AVATAR_PAYLOAD, timeout=12)
        ra2 = session.post(f"{surl}/ChooseHeadPic", headers=hdrs, data=CHOOSE_PIC_PAYLOAD, timeout=12)
        avatar_ok = (ra1.status_code == 200 and ra2.status_code == 200)
    except Exception:
        avatar_ok = False

    clean_bio = _normalize_bio(bio_text)
    if clean_bio:
        try:
            bh = dict(hdrs)
            bh["user-agent"] = "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)"
            bh["x-unity-version"] = "2018.4.12f1"
            bh["x-ga-sv"] = str(int(time.time()))
            pb = _encrypt(_proto({2: 17, 8: clean_bio, 9: 1}))
            rb = session.post(f"{surl}/UpdateSocialBasicInfo", headers=bh, data=pb, timeout=12)
            bio_ok = (rb.status_code == 200)
        except Exception:
            bio_ok = False

    return homer_ok, avatar_ok, bio_ok


def create_and_setup_account(guest, base_name: str, bio_text: str, used_names: set, name_lock: threading.Lock, region="BD", vc=None):
    reg = str(region or DEFAULT_REGION).upper()
    lang = REGION_LANG.get(reg, "en")
    session = _get_session()
    uid = guest["uid"]
    password = guest["password"]
    chosen_device = random.choice(DEVICE_NAMES)

    api_base = vc["api_base"]
    major_base = vc["major_base"]
    rel_ver = vc["release_version"]
    client_ver = vc["client_version"]

    try:
        dev_id = f"02-{uuid.uuid4()}"
        tok_body = json.dumps(
            {
                "client_id": 100067,
                "client_secret": API_HEX_KEY,
                "client_type": 2,
                "device_id": dev_id,
                "password": password,
                "response_type": "token",
                "uid": int(uid) if uid.isdigit() else uid,
            },
            separators=(",", ":"),
        )
        th = {
            "Host": _host_of(api_base),
            "User-Agent": guest["ua"],
            "Cookie": guest["cookie"],
            "Accept": "application/json",
            "Content-Type": "application/json; charset=utf-8",
            "Authorization": f"Signature {_sign(tok_body)}",
        }
        r = session.post(f"{api_base}/api/v2/oauth/guest/token:grant", headers=th, data=tok_body, timeout=10)
        if r.status_code != 200:
            return None
        j = r.json()
        if j.get("code") != 0:
            return None
        access_token = j["data"]["access_token"]
        open_id = j["data"]["open_id"]

        major_host = _host_of(major_base)
        mh = {
            "Host": major_host,
            "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "Accept-Encoding": "deflate, gzip",
            "X-GA-SV": str(int(time.time())),
            "Authorization": f"Bearer {access_token}",
            "X-GA": "v1 1",
            "ReleaseVersion": rel_ver,
            "Content-Type": "application/octet-stream",
            "X-Unity-Version": "2018.4.12f1",
        }
        ml_hdr = {
            "Host": major_host,
            "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "Accept": "*/*",
            "Accept-Encoding": "deflate, gzip",
            "X-GA-SV": str(int(time.time())),
            "Authorization": "Bearer ",
            "X-GA": "v1 1",
            "ReleaseVersion": rel_ver,
            "Content-Type": "application/x-www-form-urlencoded",
            "X-Unity-Version": "2018.4.12f1",
        }

        def _pick_cand(ascii_fb=False):
            with name_lock:
                return _build_clean_name(base_name, used_names, ascii_fallback=ascii_fb)

        def _do_major_register():
            for cand_name in (_pick_cand(False), _pick_cand(False), _pick_cand(True)):
                enc_reg = _encrypt(_proto({
                    1: cand_name,
                    2: access_token,
                    3: open_id,
                    5: 102000007,
                    6: 4,
                    7: 1,
                    13: 1,
                    14: _field14(open_id),
                    15: lang,
                    16: 1,
                    22: FIELD_22,
                }))
                rr = session.post(f"{major_base}/MajorRegister", headers=mh, data=enc_reg, timeout=10)
                if rr.status_code == 200:
                    res_code = _major_register_result(rr.content)
                    if res_code in (None, 1):
                        return cand_name
                elif "dirty" not in (rr.text or "").lower():
                    return None
            return None

        name = _do_major_register()
        if not name:
            return None

        enc_login = _login_proto(open_id, access_token, lang, reg, client_ver=client_ver, device_name=chosen_device)

        login_resp = None
        for attempt in range(1, 5):
            if attempt > 1:
                time.sleep(0.35 if attempt == 2 else 0.7)
            r = session.post(f"{major_base}/MajorLogin", headers=ml_hdr, data=enc_login, timeout=10)
            if r.status_code == 200 and len(r.content) >= 20:
                login_resp = r
                break
            body_txt = _format_resp(r.content)
            if r.status_code == 404 and "account_not_found" in body_txt and attempt < 4:
                new_name = _do_major_register()
                if new_name:
                    name = new_name
                continue
            return None

        if login_resp is None:
            return None

        parsed = _extract_major_login(login_resp.content)
        if parsed and parsed.get("jwt"):
            jwt_token = parsed["jwt"]
            surl = parsed.get("url")
            acc_id = parsed.get("account_id")
        else:
            m = re.search(rb"eyJ[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+", login_resp.content)
            if not m:
                return None
            jwt_token = m.group(0).decode("utf-8", errors="ignore")
            surl = None
            acc_id = None

        claims = _decode_jwt_claims(jwt_token)
        lock_reg = str(claims.get("lock_region") or claims.get("noti_region") or "").upper()
        target_aliases = REGION_ALIASES.get(reg, [reg])

        if (not surl) or (lock_reg not in target_aliases):
            ch_hdr = dict(ml_hdr)
            ch_hdr["Authorization"] = f"Bearer {jwt_token}"
            for reg_try in target_aliases:
                cr = session.post(
                    f"{major_base}/ChooseRegion",
                    headers=ch_hdr,
                    data=_encrypt(_proto({1: reg_try})),
                    timeout=10,
                )
                if cr.status_code == 200:
                    time.sleep(0.25)
                    r2 = session.post(f"{major_base}/MajorLogin", headers=ml_hdr, data=enc_login, timeout=10)
                    if r2.status_code == 200:
                        p2 = _extract_major_login(r2.content)
                        if p2 and p2.get("jwt"):
                            jwt_token = p2["jwt"]
                            surl = p2.get("url") or surl
                            acc_id = p2.get("account_id") or acc_id
                            claims = _decode_jwt_claims(jwt_token)
                        else:
                            m2 = re.search(rb"eyJ[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+", r2.content)
                            if m2:
                                jwt_token = m2.group(0).decode("utf-8", errors="ignore")
                                claims = _decode_jwt_claims(jwt_token)
                    break

        if not surl:
            surl = CLIENT_BASE_FALLBACK.get(reg, "https://clientbp.ppmainecoonghj.com")
        if not surl.startswith(("http://", "https://")):
            surl = "https://" + surl
        surl = surl.rstrip("/")

        gld_hdr = {
            "Host": _host_of(surl),
            "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "Accept": "*/*",
            "Accept-Encoding": "deflate, gzip",
            "X-GA-SV": str(int(time.time())),
            "Authorization": f"Bearer {jwt_token}",
            "X-GA": "v1 1",
            "ReleaseVersion": rel_ver,
            "Content-Type": "application/x-www-form-urlencoded",
            "X-Unity-Version": "2018.4.12f1",
        }
        gr = session.post(f"{surl}/GetLoginData", headers=gld_hdr, data=enc_login, timeout=12)
        if gr.status_code != 200 or not gr.content:
            return None

        ld = None
        for off in (0, 64, 48, 32, 80, 16, 128, 8, 96):
            if off >= len(gr.content):
                continue
            c = _dec_proto(gr.content[off:])
            if c and len(c) >= 3:
                ld = c
                break
        if not ld:
            return None

        acc_id = acc_id or ld.get(1) or ld.get(5) or claims.get("account_id") or claims.get("external_id") or claims.get("uid")
        if not acc_id:
            return None

        clean_bio = _normalize_bio(bio_text)
        homer_ok, avatar_ok, bio_ok = _apply_homer_avatar_bio(session, jwt_token, surl, rel_ver, clean_bio)

        return {
            "uid": str(uid),
            "password": str(password),
            "account_id": str(acc_id),
            "name": name,
            "region": reg,
            "bio": clean_bio,
            "homer": "OK" if homer_ok else "NO",
            "avatar": "OK" if avatar_ok else "NO",
            "bio_status": "OK" if bio_ok else "NO",
            "date_created": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }

    except Exception:
        return None


# ═══════════════════════════════════════════════════════════════
#  FLASK WEB APPLICATION & LUXURY UI
# ═══════════════════════════════════════════════════════════════
app = Flask(__name__)
init_db()

MAIN_HTML = r"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Xxmahdipy — مولد الحسابات الأسطوري</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800;900&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
<style>
:root {
  --bg: #07090f;
  --bg-2: #0d121d;
  --card: rgba(16, 22, 36, 0.78);
  --card-solid: #111827;
  --border: rgba(255, 255, 255, 0.08);
  --border-gold: rgba(245, 197, 66, 0.35);
  --gold: #f5c542;
  --gold-2: #ffdf73;
  --cyan: #22d3ee;
  --violet: #a855f7;
  --emerald: #10b981;
  --rose: #f43f5e;
  --text: #f8fafc;
  --muted: #94a3b8;
}
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
  font-family: 'Cairo', sans-serif;
  background: var(--bg);
  color: var(--text);
  min-height: 100vh;
  overflow-x: hidden;
  background-image:
    radial-gradient(circle at 15% 12%, rgba(245, 197, 66, 0.13), transparent 36%),
    radial-gradient(circle at 85% 18%, rgba(34, 211, 238, 0.12), transparent 38%),
    radial-gradient(circle at 50% 85%, rgba(168, 85, 247, 0.11), transparent 42%);
}
.mono { font-family: 'JetBrains Mono', monospace; }

.topbar {
  position: sticky; top: 0; z-index: 40;
  backdrop-filter: blur(18px);
  background: rgba(7, 9, 15, 0.78);
  border-bottom: 1px solid var(--border);
  padding: 14px 24px;
  display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
}
.brand {
  display: flex; align-items: center; gap: 12px;
}
.brand-badge {
  width: 44px; height: 44px; border-radius: 14px;
  background: linear-gradient(135deg, var(--gold), #d97706);
  display: grid; place-items: center;
  font-weight: 900; font-size: 20px; color: #090c14;
  box-shadow: 0 0 28px rgba(245, 197, 66, 0.35);
}
.brand-title { font-size: 20px; font-weight: 900; letter-spacing: 0.3px; }
.brand-title span { color: var(--gold); }
.brand-sub { font-size: 12px; color: var(--muted); }

.top-actions { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.pill {
  padding: 6px 12px; border-radius: 999px; font-size: 12px; font-weight: 700;
  background: rgba(255,255,255,0.05); border: 1px solid var(--border); color: var(--text);
  display: inline-flex; align-items: center; gap: 6px;
}
.dot { width: 8px; height: 8px; border-radius: 50%; background: var(--emerald); box-shadow: 0 0 10px var(--emerald); }

.container { max-width: 1180px; margin: 28px auto; padding: 0 18px 60px; }

.hero {
  background: linear-gradient(135deg, rgba(20, 27, 45, 0.92), rgba(13, 18, 30, 0.88));
  border: 1px solid var(--border-gold);
  border-radius: 24px;
  padding: 28px;
  position: relative;
  overflow: hidden;
  box-shadow: 0 24px 60px rgba(0, 0, 0, 0.55);
  margin-bottom: 24px;
}
.hero::after {
  content: "Xxmahdipy";
  position: absolute; left: -16px; bottom: -26px;
  font-size: 92px; font-weight: 900; color: rgba(245, 197, 66, 0.04);
  pointer-events: none; user-select: none;
}
.hero h1 { font-size: 28px; font-weight: 900; margin-bottom: 8px; }
.hero h1 span { background: linear-gradient(90deg, var(--gold), var(--cyan)); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.hero p { color: var(--muted); font-size: 14px; line-height: 1.7; max-width: 780px; }

.announcement {
  margin-top: 16px;
  background: rgba(245, 197, 66, 0.08);
  border: 1px solid rgba(245, 197, 66, 0.25);
  border-radius: 14px;
  padding: 12px 16px;
  font-size: 13px; color: var(--gold-2);
  display: flex; align-items: center; gap: 10px;
}

.grid-2 { display: grid; grid-template-columns: 1.15fr 0.85fr; gap: 22px; }
@media (max-width: 900px) { .grid-2 { grid-template-columns: 1fr; } }

.card {
  background: var(--card);
  backdrop-filter: blur(16px);
  border: 1px solid var(--border);
  border-radius: 22px;
  padding: 24px;
  box-shadow: 0 18px 40px rgba(0, 0, 0, 0.35);
}
.card-head {
  display: flex; align-items: center; justify-content: space-between;
  margin-bottom: 18px; padding-bottom: 12px; border-bottom: 1px solid var(--border);
}
.card-title { font-size: 18px; font-weight: 800; display: flex; align-items: center; gap: 8px; }

.form-group { margin-bottom: 16px; }
label { display: block; font-size: 13px; font-weight: 700; color: #cbd5e1; margin-bottom: 7px; }
.hint { font-size: 11.5px; color: var(--muted); margin-top: 5px; }

input, select, textarea {
  width: 100%;
  background: rgba(8, 12, 22, 0.85);
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 14px;
  padding: 12px 14px;
  color: var(--text);
  font-family: inherit;
  font-size: 14px;
  transition: 0.2s;
}
input:focus, select:focus, textarea:focus {
  outline: none;
  border-color: var(--gold);
  box-shadow: 0 0 0 3px rgba(245, 197, 66, 0.15);
}
textarea { min-height: 82px; resize: vertical; }

.key-row { display: flex; gap: 10px; }
.btn {
  border: none; border-radius: 14px; padding: 12px 18px;
  font-family: inherit; font-weight: 800; font-size: 14px;
  cursor: pointer; transition: 0.2s; display: inline-flex; align-items: center; justify-content: center; gap: 8px;
}
.btn:disabled { opacity: 0.5; cursor: not-allowed; }
.btn-gold {
  background: linear-gradient(135deg, var(--gold), #eab308);
  color: #090d16;
  box-shadow: 0 8px 24px rgba(245, 197, 66, 0.28);
}
.btn-gold:hover:not(:disabled) { transform: translateY(-1px); box-shadow: 0 12px 30px rgba(245, 197, 66, 0.4); }
.btn-cyan {
  background: rgba(34, 211, 238, 0.14);
  border: 1px solid rgba(34, 211, 238, 0.35);
  color: var(--cyan);
}
.btn-cyan:hover:not(:disabled) { background: rgba(34, 211, 238, 0.24); }
.btn-ghost {
  background: rgba(255,255,255,0.06);
  border: 1px solid var(--border);
  color: var(--text);
}
.btn-ghost:hover:not(:disabled) { background: rgba(255,255,255,0.12); }
.btn-full { width: 100%; padding: 14px; font-size: 15px; }

.row-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
@media (max-width: 600px) { .row-2 { grid-template-columns: 1fr; } }

.key-status-box {
  margin-top: 10px;
  padding: 12px 14px;
  border-radius: 14px;
  background: rgba(255,255,255,0.03);
  border: 1px solid var(--border);
  font-size: 12.5px;
  display: none;
}
.key-status-box.ok { display: block; border-color: rgba(16, 185, 129, 0.35); background: rgba(16, 185, 129, 0.08); }
.key-status-box.err { display: block; border-color: rgba(244, 63, 94, 0.35); background: rgba(244, 63, 94, 0.08); color: #fda4af; }

.stats-mini { display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; margin-bottom: 16px; }
.stat-box {
  background: rgba(8, 12, 22, 0.7);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 14px;
}
.stat-val { font-size: 20px; font-weight: 900; color: var(--gold); }
.stat-lbl { font-size: 12px; color: var(--muted); margin-top: 2px; }

.console-box {
  background: #060911;
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 16px;
  padding: 14px;
  height: 250px;
  overflow-y: auto;
  font-size: 12.5px;
  line-height: 1.75;
}
.log-line { margin-bottom: 4px; }
.log-ok { color: #34d399; }
.log-err { color: #fb7185; }
.log-info { color: #38bdf8; }

.results-section { margin-top: 24px; }
.results-toolbar {
  display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
  margin-bottom: 14px;
}
.acc-list { display: grid; grid-template-columns: repeat(auto-fill, minmax(330px, 1fr)); gap: 14px; }
.acc-card {
  background: rgba(10, 15, 27, 0.9);
  border: 1px solid rgba(245, 197, 66, 0.22);
  border-radius: 18px;
  padding: 16px;
}
.acc-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }
.acc-name { font-weight: 800; font-size: 15px; color: var(--gold-2); }
.badge-reg {
  padding: 3px 9px; border-radius: 999px; font-size: 11px; font-weight: 800;
  background: rgba(34, 211, 238, 0.15); color: var(--cyan); border: 1px solid rgba(34, 211, 238, 0.3);
}
.acc-field {
  display: flex; justify-content: space-between; align-items: center; gap: 8px;
  background: rgba(255,255,255,0.03); border-radius: 10px; padding: 7px 10px;
  margin-bottom: 6px; font-size: 12px;
}
.copy-mini {
  background: rgba(255,255,255,0.08); border: none; color: var(--text);
  border-radius: 8px; padding: 3px 8px; font-size: 11px; cursor: pointer; font-family: inherit;
}
.copy-mini:hover { background: var(--gold); color: #090d16; font-weight: 700; }
.tags-row { display: flex; gap: 6px; flex-wrap: wrap; margin-top: 8px; }
.tag-ok { font-size: 11px; padding: 3px 8px; border-radius: 8px; background: rgba(16,185,129,0.14); color: #6ee7b7; }
</style>
</head>
<body>

<header class="topbar">
  <div class="brand">
    <div class="brand-badge">X</div>
    <div>
      <div class="brand-title"><span>Xxmahdipy</span> GENERATOR</div>
      <div class="brand-sub">منصة توليد الحسابات الفخمة · BD / IND / ME</div>
    </div>
  </div>
  <div class="top-actions">
    <div class="pill"><span class="dot"></span> النظام متصل وجاهز</div>
    <div class="pill mono" id="ipPill">IP: جاري الفحص...</div>
  </div>
</header>

<main class="container">
  <section class="hero">
    <h1>مرحباً بك في منصة <span>Xxmahdipy</span> الأسطورية</h1>
    <p>
      توليد حسابات متكاملة مع إعداد تلقائي لشخصية <b>Homer</b> والصورة والبايو وكلمات مرور عشوائية قوية،
      مع نظام حماية متطور يعتمد على <b>الرموز المخصصة</b> المدارة من لوحة التحكم.
    </p>
    <div class="announcement" id="announcementBox">⚡ {{ settings.get('custom_announcement', '') }}</div>
  </section>

  <div class="grid-2">
    <section class="card">
      <div class="card-head">
        <div class="card-title">🔑 تفعيل الرمز وإعداد التوليد</div>
        <span class="badge-reg">محمي برمز</span>
      </div>

      <div class="form-group">
        <label for="accessKeyInput">الرمز المخصص (مطلوب للبدء)</label>
        <div class="key-row">
          <input type="text" id="accessKeyInput" placeholder="أدخل الرمز المخصص هنا..." />
          <button type="button" class="btn btn-cyan" id="checkKeyBtn" onclick="checkKey()">فحص الرمز</button>
        </div>
        <div class="key-status-box" id="keyStatusBox"></div>
      </div>

      <div class="row-2">
        <div class="form-group">
          <label for="regionSelect">السيرفر (Server)</label>
          <select id="regionSelect">
            <option value="BD">BD — Bangladesh</option>
            <option value="IND">IND — India</option>
            <option value="ME">ME — Middle East</option>
          </select>
        </div>
        <div class="form-group">
          <label for="baseNameInput">الاسم الأساسي (Base Name)</label>
          <input type="text" id="baseNameInput" value="Xxmahdipy" placeholder="مثال: Xxmahdipy" />
        </div>
      </div>

      <div class="form-group">
        <label for="bioInput">البايو (يدعم أكثر من سطر)</label>
        <textarea id="bioInput">{{ default_bio }}</textarea>
      </div>

      <div class="row-2">
        <div class="form-group">
          <label for="countInput">عدد الحسابات المطلوب</label>
          <input type="number" id="countInput" min="1" max="50" value="2" />
        </div>
        <div class="form-group">
          <label for="threadsInput">السرعة / عدد الثريدات</label>
          <input type="number" id="threadsInput" min="1" max="16" value="{{ settings.get('default_threads', '4') }}" />
        </div>
      </div>

      <button type="button" class="btn btn-gold btn-full" id="generateBtn" onclick="startGeneration()">
        🚀 بدء توليد الحسابات الآن
      </button>
    </section>

    <section class="card">
      <div class="card-head">
        <div class="card-title">📡 رادار العمليات المباشر</div>
        <span class="mono" style="font-size:12px;color:var(--muted)" id="timerLabel">0.0s</span>
      </div>

      <div class="stats-mini">
        <div class="stat-box">
          <div class="stat-val mono" id="statGenerated">0</div>
          <div class="stat-lbl">حسابات تم توليدها</div>
        </div>
        <div class="stat-box">
          <div class="stat-val mono" id="statRemaining">—</div>
          <div class="stat-lbl">المتبقي لهذا الـ IP</div>
        </div>
      </div>

      <div class="console-box mono" id="consoleBox">
        <div class="log-line log-info">[SYSTEM] منصة Xxmahdipy جاهزة. أدخل الرمز المخصص للتحقق ثم ابدأ التوليد.</div>
      </div>
    </section>
  </div>

  <section class="card results-section" id="resultsSection" style="display:none;">
    <div class="results-toolbar">
      <div class="card-title">✨ الحسابات المولّدة (<span id="resultsCount">0</span>)</div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;">
        <button type="button" class="btn btn-ghost" onclick="copyAllAccounts()">📋 نسخ الكل</button>
        <button type="button" class="btn btn-cyan" onclick="downloadTxt()">💾 تحميل ملف TXT</button>
      </div>
    </div>
    <div class="acc-list" id="accList"></div>
  </section>
</main>

<script>
let generatedAccounts = [];

function logMsg(msg, type="info") {
  const box = document.getElementById("consoleBox");
  const d = document.createElement("div");
  d.className = "log-line log-" + type;
  const now = new Date().toLocaleTimeString("en-GB", {hour12:false});
  d.textContent = `[${now}] ${msg}`;
  box.appendChild(d);
  box.scrollTop = box.scrollHeight;
}

async function loadMeta() {
  try {
    const r = await fetch("/api/meta");
    const j = await r.json();
    if (j.ip) document.getElementById("ipPill").textContent = "IP: " + j.ip;
    if (j.announcement) document.getElementById("announcementBox").textContent = "⚡ " + j.announcement;
  } catch (e) {}
}

async function checkKey() {
  const code = document.getElementById("accessKeyInput").value.trim();
  const box = document.getElementById("keyStatusBox");
  if (!code) {
    box.className = "key-status-box err";
    box.textContent = "يرجى كتابة الرمز المخصص أولاً.";
    return null;
  }
  try {
    const r = await fetch("/api/check_key", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({code})
    });
    const j = await r.json();
    if (!j.valid) {
      box.className = "key-status-box err";
      box.textContent = "❌ " + j.message;
      document.getElementById("statRemaining").textContent = "—";
      return null;
    }
    box.className = "key-status-box ok";
    box.innerHTML = `✅ <b>الرمز فعّال</b> · المتبقي لهذا الـ IP: <b>${j.info.remaining_for_ip}</b> من <b>${j.info.max_accounts_per_ip}</b> · الأجهزة المستخدمة: <b>${j.info.used_ips_count}/${Math.min(j.info.max_total_ips, j.info.allowed_ips_limit)}</b> · ينتهي: <span class="mono">${j.info.expires_at_str}</span>`;
    document.getElementById("statRemaining").textContent = j.info.remaining_for_ip;
    logMsg(`تم التحقق من الرمز [${code}] بنجاح. المتبقي لهذا الـ IP: ${j.info.remaining_for_ip}`, "ok");
    return j.info;
  } catch (e) {
    box.className = "key-status-box err";
    box.textContent = "حدث خطأ أثناء الاتصال بالخادم.";
    return null;
  }
}

async function startGeneration() {
  const code = document.getElementById("accessKeyInput").value.trim();
  const region = document.getElementById("regionSelect").value;
  const base_name = document.getElementById("baseNameInput").value.trim() || "Xxmahdipy";
  const bio = document.getElementById("bioInput").value;
  const count = parseInt(document.getElementById("countInput").value || "1", 10);
  const threads = parseInt(document.getElementById("threadsInput").value || "4", 10);

  const btn = document.getElementById("generateBtn");
  btn.disabled = true;
  btn.textContent = "⏳ جاري التوليد...";
  const tStart = performance.now();
  const timerEl = document.getElementById("timerLabel");
  const tInt = setInterval(() => {
    timerEl.textContent = ((performance.now() - tStart) / 1000).toFixed(1) + "s";
  }, 150);

  logMsg(`بدء طلب توليد (${count}) حساب على سيرفر [${region}] بسرعة [${threads}]...`, "info");

  try {
    const r = await fetch("/api/generate", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({code, region, base_name, bio, count, threads})
    });
    const j = await r.json();
    clearInterval(tInt);
    timerEl.textContent = ((performance.now() - tStart) / 1000).toFixed(1) + "s";

    if (!r.ok || !j.ok) {
      logMsg(j.message || "تعذر إتمام عملية التوليد.", "err");
      alert(j.message || "تعذر إتمام عملية التوليد.");
      return;
    }

    if (j.accounts && j.accounts.length > 0) {
      generatedAccounts = generatedAccounts.concat(j.accounts);
      renderAccounts();
      document.getElementById("statGenerated").textContent = generatedAccounts.length;
      if (j.remaining_for_ip !== undefined) {
        document.getElementById("statRemaining").textContent = j.remaining_for_ip;
      }
      logMsg(`تم توليد (${j.accounts.length}) حساب بنجاح بواسطة Xxmahdipy!`, "ok");
    }
    if (j.partial_warning) {
      logMsg(j.partial_warning, "err");
    }
  } catch (e) {
    clearInterval(tInt);
    logMsg("خطأ في الشبكة أثناء التوليد: " + e.message, "err");
  } finally {
    btn.disabled = false;
    btn.textContent = "🚀 بدء توليد الحسابات الآن";
  }
}

function renderAccounts() {
  const sec = document.getElementById("resultsSection");
  const list = document.getElementById("accList");
  const cnt = document.getElementById("resultsCount");
  sec.style.display = "block";
  cnt.textContent = generatedAccounts.length;
  list.innerHTML = "";

  generatedAccounts.forEach((a, idx) => {
    const card = document.createElement("div");
    card.className = "acc-card";
    card.innerHTML = `
      <div class="acc-top">
        <div class="acc-name">#${idx + 1} · ${escapeHtml(a.name)}</div>
        <span class="badge-reg">${escapeHtml(a.region)}</span>
      </div>
      <div class="acc-field"><span>UID:</span><span class="mono">${escapeHtml(a.uid)}</span><button class="copy-mini" onclick="copyText('${escapeJs(a.uid)}')">نسخ</button></div>
      <div class="acc-field"><span>PASS:</span><span class="mono">${escapeHtml(a.password)}</span><button class="copy-mini" onclick="copyText('${escapeJs(a.password)}')">نسخ</button></div>
      <div class="acc-field"><span>ACC ID:</span><span class="mono">${escapeHtml(a.account_id)}</span><button class="copy-mini" onclick="copyText('${escapeJs(a.account_id)}')">نسخ</button></div>
      <div class="tags-row">
        <span class="tag-ok">Homer: ${a.homer}</span>
        <span class="tag-ok">Avatar: ${a.avatar}</span>
        <span class="tag-ok">Bio: ${a.bio_status}</span>
      </div>
    `;
    list.appendChild(card);
  });
}

function escapeHtml(s) {
  return String(s || "").replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
}
function escapeJs(s) {
  return String(s || "").replace(/\\/g, "\\\\").replace(/'/g, "\\'");
}
function copyText(t) {
  navigator.clipboard.writeText(t);
  logMsg("تم نسخ القيمة إلى الحافظة.", "info");
}
function formatAccountsText() {
  return generatedAccounts.map((a, i) =>
    `[${i+1}] UID: ${a.uid} | PASS: ${a.password} | NAME: ${a.name} | REGION: ${a.region} | HOMER: ${a.homer} | AVATAR: ${a.avatar} | BIO: ${(a.bio||'').replace(/\n/g,' / ')}`
  ).join("\n");
}
function copyAllAccounts() {
  if (!generatedAccounts.length) return;
  copyText(formatAccountsText());
}
function downloadTxt() {
  if (!generatedAccounts.length) return;
  const blob = new Blob([formatAccountsText() + "\n"], {type: "text/plain;charset=utf-8"});
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "Xxmahdipy_accounts.txt";
  a.click();
  URL.revokeObjectURL(url);
}

loadMeta();
</script>
</body>
</html>
"""

ADMIN_HTML = r"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Xxmahdipy — لوحة تحكم الأدمن الأسطورية</title>
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800;900&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
<style>
:root {
  --bg: #06080e;
  --card: #101624;
  --card-2: #151d30;
  --border: rgba(255,255,255,0.08);
  --gold: #f5c542;
  --cyan: #22d3ee;
  --violet: #a855f7;
  --emerald: #10b981;
  --rose: #f43f5e;
  --amber: #f59e0b;
  --text: #f8fafc;
  --muted: #94a3b8;
}
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
  font-family: 'Cairo', sans-serif;
  background: var(--bg);
  color: var(--text);
  min-height: 100vh;
  background-image:
    radial-gradient(circle at 12% 10%, rgba(245,197,66,0.12), transparent 35%),
    radial-gradient(circle at 88% 15%, rgba(168,85,247,0.12), transparent 35%);
}
.mono { font-family: 'JetBrains Mono', monospace; }
.topbar {
  background: rgba(10,14,24,0.92);
  border-bottom: 1px solid var(--border);
  padding: 14px 24px;
  display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;
  position: sticky; top: 0; z-index: 30; backdrop-filter: blur(14px);
}
.title-wrap { display: flex; align-items: center; gap: 12px; }
.logo {
  width: 42px; height: 42px; border-radius: 12px;
  background: linear-gradient(135deg, var(--gold), var(--violet));
  display: grid; place-items: center; font-weight: 900; color: #fff; font-size: 18px;
}
.container { max-width: 1320px; margin: 24px auto; padding: 0 18px 60px; }

.kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 14px; margin-bottom: 22px; }
.kpi {
  background: var(--card); border: 1px solid var(--border); border-radius: 18px; padding: 16px;
}
.kpi .num { font-size: 24px; font-weight: 900; color: var(--gold); }
.kpi .lbl { font-size: 12px; color: var(--muted); margin-top: 2px; }

.tabs { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 20px; }
.tab-btn {
  padding: 10px 16px; border-radius: 12px; border: 1px solid var(--border);
  background: var(--card); color: var(--muted); font-family: inherit; font-weight: 800; font-size: 13px; cursor: pointer;
}
.tab-btn.active { background: linear-gradient(135deg, var(--gold), #eab308); color: #090d16; border-color: transparent; }

.panel { display: none; }
.panel.active { display: block; }

.card {
  background: var(--card); border: 1px solid var(--border); border-radius: 20px; padding: 22px; margin-bottom: 20px;
}
.card-title { font-size: 17px; font-weight: 800; margin-bottom: 16px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; }

.grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
@media (max-width: 900px) { .grid-2 { grid-template-columns: 1fr; } }

.form-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 14px; }
label { display: block; font-size: 12.5px; font-weight: 700; color: #cbd5e1; margin-bottom: 6px; }
input, select, textarea {
  width: 100%; background: #080c15; border: 1px solid rgba(255,255,255,0.12);
  border-radius: 12px; padding: 11px 13px; color: var(--text); font-family: inherit; font-size: 13.5px;
}
input:focus, select:focus, textarea:focus { outline: none; border-color: var(--gold); }

.btn {
  border: none; border-radius: 12px; padding: 11px 16px; font-family: inherit;
  font-weight: 800; font-size: 13px; cursor: pointer; transition: 0.18s; display: inline-flex; align-items: center; gap: 6px;
}
.btn-gold { background: linear-gradient(135deg, var(--gold), #eab308); color: #090d16; }
.btn-cyan { background: rgba(34,211,238,0.15); color: var(--cyan); border: 1px solid rgba(34,211,238,0.35); }
.btn-emerald { background: rgba(16,185,129,0.16); color: #34d399; border: 1px solid rgba(16,185,129,0.35); }
.btn-rose { background: rgba(244,63,94,0.16); color: #fb7185; border: 1px solid rgba(244,63,94,0.35); }
.btn-ghost { background: rgba(255,255,255,0.06); color: var(--text); border: 1px solid var(--border); }
.btn-sm { padding: 6px 11px; font-size: 11.5px; border-radius: 9px; }

.table-wrap { overflow-x: auto; }
table { width: 100%; border-collapse: collapse; font-size: 12.5px; }
th, td { padding: 11px 12px; text-align: right; border-bottom: 1px solid rgba(255,255,255,0.06); }
th { color: var(--muted); font-weight: 700; background: rgba(255,255,255,0.02); }
tr:hover td { background: rgba(255,255,255,0.02); }

.badge { padding: 3px 9px; border-radius: 999px; font-size: 11px; font-weight: 800; display: inline-block; }
.b-ok { background: rgba(16,185,129,0.15); color: #34d399; }
.b-err { background: rgba(244,63,94,0.15); color: #fb7185; }
.b-warn { background: rgba(245,158,11,0.15); color: #fbbf24; }

.toast {
  position: fixed; bottom: 22px; left: 22px; z-index: 99;
  background: #131c31; border: 1px solid var(--gold); color: var(--text);
  padding: 12px 18px; border-radius: 14px; font-size: 13px; font-weight: 700;
  box-shadow: 0 14px 35px rgba(0,0,0,0.5); display: none;
}
</style>
</head>
<body>

<header class="topbar">
  <div class="title-wrap">
    <div class="logo">⚡</div>
    <div>
      <div style="font-size:18px;font-weight:900;">لوحة تحكم الأدمن · <span style="color:var(--gold)">Xxmahdipy</span></div>
      <div style="font-size:12px;color:var(--muted)">إدارة الرموز المخصصة · الحدود · الأجهزة · السجلات · البروكسيات</div>
    </div>
  </div>
  <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;">
    <a href="/" class="btn btn-ghost btn-sm">🏠 واجهة التوليد</a>
    <button class="btn btn-cyan btn-sm" onclick="refreshAll()">🔄 تحديث البيانات</button>
  </div>
</header>

<main class="container">
  <div class="kpis" id="kpiRow">
    <div class="kpi"><div class="num mono" id="kTotalKeys">0</div><div class="lbl">إجمالي الرموز</div></div>
    <div class="kpi"><div class="num mono" id="kActiveKeys">0</div><div class="lbl">الرموز النشطة</div></div>
    <div class="kpi"><div class="num mono" id="kTotalAccs">0</div><div class="lbl">الحسابات المولّدة</div></div>
    <div class="kpi"><div class="num mono" id="kTotalIps">0</div><div class="lbl">عناوين IP المسجلة</div></div>
    <div class="kpi"><div class="num mono" id="kBannedIps">0</div><div class="lbl">عناوين IP المحظورة</div></div>
  </div>

  <div class="tabs">
    <button class="tab-btn active" onclick="switchTab('keysTab', this)">🔑 إدارة وإنشاء الرموز</button>
    <button class="tab-btn" onclick="switchTab('accountsTab', this)">📦 قاعدة الحسابات المولّدة</button>
    <button class="tab-btn" onclick="switchTab('ipsTab', this)">🛡️ تتبع وحظر الـ IP</button>
    <button class="tab-btn" onclick="switchTab('toolsTab', this)">⚙️ إعدادات النظام والبروكسيات</button>
    <button class="tab-btn" onclick="switchTab('logsTab', this)">📜 سجل النشاطات</button>
  </div>

  <!-- TAB 1: KEYS -->
  <section class="panel active" id="keysTab">
    <div class="card">
      <div class="card-title">
        <span>➕ إنشـاء رمز مخصص جديد</span>
        <button type="button" class="btn btn-ghost btn-sm" onclick="autoFillRandomCode()">🎲 توليد رمز عشوائي</button>
      </div>
      <div class="form-grid">
        <div>
          <label>ضع الرمز :</label>
          <input type="text" id="newCode" placeholder="مثال: MAHDI-VIP-2026" />
        </div>
        <div>
          <label>ضع عدد الـ IP المسموحة :</label>
          <input type="number" id="newAllowedIps" min="1" value="2" />
        </div>
        <div>
          <label>ضع عدد الحسابات للـ IP الواحد :</label>
          <input type="number" id="newAccsPerIp" min="1" value="10" />
        </div>
        <div>
          <label>ضع حد أقصى لاستخدام المفتاح (كم IP يستخدم المفتاح) :</label>
          <input type="number" id="newMaxTotalIps" min="1" value="2" />
        </div>
        <div>
          <label>ضع عدد الأيام :</label>
          <input type="number" id="newDays" min="1" value="30" />
        </div>
        <div>
          <label>ملاحظة / وصف الرمز (اختياري) :</label>
          <input type="text" id="newNote" placeholder="مثال: باقة VIP لعضو مميز" />
        </div>
      </div>
      <div style="margin-top:16px;display:flex;gap:10px;flex-wrap:wrap;">
        <button type="button" class="btn btn-gold" onclick="createKey()">✨ إنشاء رمز</button>
      </div>
    </div>

    <div class="card">
      <div class="card-title">📋 قائمة الرموز المنشأة وحالة استخدامها</div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>الرمز</th>
              <th>IP المسموحة</th>
              <th>حسابات/IP</th>
              <th>حد أقصى IP</th>
              <th>المستخدم حالياً</th>
              <th>الانتهاء</th>
              <th>الحالة</th>
              <th>إجراءات</th>
            </tr>
          </thead>
          <tbody id="keysTableBody"></tbody>
        </table>
      </div>
    </div>
  </section>

  <!-- TAB 2: ACCOUNTS -->
  <section class="panel" id="accountsTab">
    <div class="card">
      <div class="card-title">
        <span>📦 جميع الحسابات المولّدة في النظام</span>
        <div style="display:flex;gap:8px;flex-wrap:wrap;">
          <input type="text" id="accSearch" placeholder="بحث بـ UID أو الاسم أو الرمز..." style="width:230px;padding:7px 11px;" oninput="renderAccountsTable()" />
          <a href="/admin/export_accounts?key={{ admin_key }}" class="btn btn-emerald btn-sm">⬇️ تحميل الكل TXT</a>
          <button type="button" class="btn btn-rose btn-sm" onclick="clearAccounts()">🗑️ مسح الحسابات</button>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>#</th>
              <th>الاسم</th>
              <th>UID</th>
              <th>كلمة المرور</th>
              <th>السيرفر</th>
              <th>الرمز</th>
              <th>IP</th>
              <th>التاريخ</th>
            </tr>
          </thead>
          <tbody id="accountsTableBody"></tbody>
        </table>
      </div>
    </div>
  </section>

  <!-- TAB 3: IPS -->
  <section class="panel" id="ipsTab">
    <div class="grid-2">
      <div class="card">
        <div class="card-title">🌐 استخدام الرموز حسب الـ IP</div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>الرمز</th>
                <th>عنوان IP</th>
                <th>الحسابات المولّدة</th>
                <th>آخر نشاط</th>
                <th>إجراء</th>
              </tr>
            </thead>
            <tbody id="ipUsageBody"></tbody>
          </table>
        </div>
      </div>

      <div class="card">
        <div class="card-title">🚫 حظر عنوان IP يدوياً وإدارة المحظورين</div>
        <div style="display:flex;gap:8px;margin-bottom:14px;">
          <input type="text" id="banIpInput" placeholder="أدخل عنوان IP مثل 192.168.1.1" />
          <button type="button" class="btn btn-rose" onclick="banIp()">حظر IP</button>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>IP المحظور</th>
                <th>السبب</th>
                <th>إلغاء الحظر</th>
              </tr>
            </thead>
            <tbody id="bannedIpsBody"></tbody>
          </table>
        </div>
      </div>
    </div>
  </section>

  <!-- TAB 4: TOOLS & SETTINGS -->
  <section class="panel" id="toolsTab">
    <div class="grid-2">
      <div class="card">
        <div class="card-title">⚙️ إعدادات المنصة والأداء</div>
        <div class="form-grid">
          <div>
            <label>وضع الصيانة (Maintenance Mode)</label>
            <select id="setMaintenance">
              <option value="0">متاح للجميع (مفتوح)</option>
              <option value="1">وضع الصيانة (إيقاف التوليد مؤقتاً)</option>
            </select>
          </div>
          <div>
            <label>السرعة الافتراضية (Threads)</label>
            <input type="number" id="setThreads" min="1" max="16" value="4" />
          </div>
          <div>
            <label>الفاصل الزمني للتسجيل (ثواني)</label>
            <input type="number" step="0.05" id="setInterval" min="0.05" max="5" value="0.15" />
          </div>
        </div>
        <div style="margin-top:12px;">
          <label>رسالة الإعلان / التنبيه في الصفحة الرئيسية</label>
          <textarea id="setAnnouncement"></textarea>
        </div>
        <div style="margin-top:14px;display:flex;gap:10px;flex-wrap:wrap;">
          <button type="button" class="btn btn-gold" onclick="saveSettings()">💾 حفظ الإعدادات</button>
          <button type="button" class="btn btn-cyan" onclick="testVersionApi()">🩺 فحص اتصال سيرفرات اللعبة</button>
        </div>
        <pre id="diagOutput" class="mono" style="margin-top:12px;background:#070a12;padding:12px;border-radius:12px;font-size:11.5px;color:#38bdf8;white-space:pre-wrap;display:none;"></pre>
      </div>

      <div class="card">
        <div class="card-title">🔌 إدارة ملف البروكسيات (proxies.txt)</div>
        <p style="font-size:12.5px;color:var(--muted);margin-bottom:10px;">
          ضع كل بروكسي في سطر مستقل (مثال: <code>ip:port</code> أو <code>http://user:pass@ip:port</code>). اتركه فارغاً لاستخدام الاتصال المباشر.
        </p>
        <textarea id="proxiesEditor" style="min-height:190px;" class="mono"></textarea>
        <div style="margin-top:12px;display:flex;gap:10px;">
          <button type="button" class="btn btn-emerald" onclick="saveProxies()">💾 حفظ البروكسيات</button>
        </div>
      </div>
    </div>
  </section>

  <!-- TAB 5: LOGS -->
  <section class="panel" id="logsTab">
    <div class="card">
      <div class="card-title">
        <span>📜 سجل النشاطات والعمليات</span>
        <button type="button" class="btn btn-rose btn-sm" onclick="clearLogs()">🗑️ مسح السجل</button>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>النوع</th>
              <th>الرمز</th>
              <th>IP</th>
              <th>التفاصيل</th>
              <th>الوقت</th>
            </tr>
          </thead>
          <tbody id="logsBody"></tbody>
        </table>
      </div>
    </div>
  </section>
</main>

<div class="toast" id="toastBox"></div>

<script>
const ADMIN_KEY = {{ admin_key | tojson }};
let cachedAccounts = [];

function showToast(msg) {
  const t = document.getElementById("toastBox");
  t.textContent = msg;
  t.style.display = "block";
  clearTimeout(window._toastTimer);
  window._toastTimer = setTimeout(() => { t.style.display = "none"; }, 3200);
}

function switchTab(id, btn) {
  document.querySelectorAll(".panel").forEach(p => p.classList.remove("active"));
  document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
  document.getElementById(id).classList.add("active");
  btn.classList.add("active");
}

function autoFillRandomCode() {
  const rnd = Math.random().toString(36).substring(2, 7).toUpperCase();
  document.getElementById("newCode").value = `MAHDI-${rnd}-VIP`;
}

async function apiAdmin(path, method="GET", body=null) {
  const sep = path.includes("?") ? "&" : "?";
  const url = `${path}${sep}key=${encodeURIComponent(ADMIN_KEY)}`;
  const opts = {method, headers: {"Content-Type": "application/json"}};
  if (body) opts.body = JSON.stringify(body);
  const r = await fetch(url, opts);
  return await r.json();
}

async function refreshAll() {
  const d = await apiAdmin("/api/admin/dashboard");
  if (!d.ok) { showToast(d.message || "خطأ في تحميل البيانات"); return; }

  document.getElementById("kTotalKeys").textContent = d.kpis.total_keys;
  document.getElementById("kActiveKeys").textContent = d.kpis.active_keys;
  document.getElementById("kTotalAccs").textContent = d.kpis.total_accounts;
  document.getElementById("kTotalIps").textContent = d.kpis.total_ips;
  document.getElementById("kBannedIps").textContent = d.kpis.banned_ips;

  // Keys table
  const kb = document.getElementById("keysTableBody");
  kb.innerHTML = "";
  d.keys.forEach(k => {
    const tr = document.createElement("tr");
    const statusBadge = k.is_expired
      ? `<span class="badge b-err">منتهي</span>`
      : (k.is_active ? `<span class="badge b-ok">نشط</span>` : `<span class="badge b-warn">معطّل</span>`);
    tr.innerHTML = `
      <td class="mono" style="color:var(--gold);font-weight:700;">${esc(k.code)}</td>
      <td class="mono">${k.allowed_ips_limit}</td>
      <td class="mono">${k.max_accounts_per_ip}</td>
      <td class="mono">${k.max_total_ips}</td>
      <td class="mono">${k.used_ips_count} IP / ${k.used_accounts_count} حس</td>
      <td class="mono">${esc(k.expires_at_str)}</td>
      <td>${statusBadge}</td>
      <td>
        <button class="btn btn-ghost btn-sm" onclick="toggleKey('${escJs(k.code)}')">تبديل الحالة</button>
        <button class="btn btn-rose btn-sm" onclick="deleteKey('${escJs(k.code)}')">حذف</button>
      </td>
    `;
    kb.appendChild(tr);
  });

  // Accounts
  cachedAccounts = d.accounts || [];
  renderAccountsTable();

  // IP usage
  const iub = document.getElementById("ipUsageBody");
  iub.innerHTML = "";
  (d.ip_usage || []).forEach(u => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td class="mono">${esc(u.key_code)}</td>
      <td class="mono">${esc(u.ip_address)}</td>
      <td class="mono" style="color:var(--emerald);font-weight:700;">${u.accounts_generated}</td>
      <td class="mono">${esc(u.last_seen)}</td>
      <td><button class="btn btn-rose btn-sm" onclick="quickBan('${escJs(u.ip_address)}')">حظر</button></td>
    `;
    iub.appendChild(tr);
  });

  // Banned IPs
  const bb = document.getElementById("bannedIpsBody");
  bb.innerHTML = "";
  (d.banned_ips || []).forEach(b => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td class="mono" style="color:var(--rose);">${esc(b.ip_address)}</td>
      <td>${esc(b.reason)}</td>
      <td><button class="btn btn-emerald btn-sm" onclick="unbanIp('${escJs(b.ip_address)}')">فك الحظر</button></td>
    `;
    bb.appendChild(tr);
  });

  // Settings & Proxies
  document.getElementById("setMaintenance").value = d.settings.maintenance_mode || "0";
  document.getElementById("setThreads").value = d.settings.default_threads || "4";
  document.getElementById("setInterval").value = d.settings.register_interval || "0.15";
  document.getElementById("setAnnouncement").value = d.settings.custom_announcement || "";
  document.getElementById("proxiesEditor").value = d.proxies_text || "";

  // Logs
  const lb = document.getElementById("logsBody");
  lb.innerHTML = "";
  (d.logs || []).forEach(l => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td><span class="badge b-ok">${esc(l.event_type)}</span></td>
      <td class="mono">${esc(l.key_code)}</td>
      <td class="mono">${esc(l.ip_address)}</td>
      <td>${esc(l.details)}</td>
      <td class="mono">${esc(l.created_at)}</td>
    `;
    lb.appendChild(tr);
  });
}

function renderAccountsTable() {
  const q = (document.getElementById("accSearch").value || "").toLowerCase().trim();
  const ab = document.getElementById("accountsTableBody");
  ab.innerHTML = "";
  const filtered = cachedAccounts.filter(a =>
    !q ||
    String(a.name).toLowerCase().includes(q) ||
    String(a.uid).toLowerCase().includes(q) ||
    String(a.key_code).toLowerCase().includes(q) ||
    String(a.ip_address).toLowerCase().includes(q)
  );
  filtered.forEach((a, i) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td class="mono">${i + 1}</td>
      <td style="font-weight:700;color:var(--gold);">${esc(a.name)}</td>
      <td class="mono">${esc(a.uid)}</td>
      <td class="mono">${esc(a.password)}</td>
      <td><span class="badge b-ok">${esc(a.region)}</span></td>
      <td class="mono">${esc(a.key_code)}</td>
      <td class="mono">${esc(a.ip_address)}</td>
      <td class="mono">${esc(a.created_at)}</td>
    `;
    ab.appendChild(tr);
  });
}

async function createKey() {
  const payload = {
    code: document.getElementById("newCode").value.trim(),
    allowed_ips_limit: parseInt(document.getElementById("newAllowedIps").value || "1", 10),
    max_accounts_per_ip: parseInt(document.getElementById("newAccsPerIp").value || "5", 10),
    max_total_ips: parseInt(document.getElementById("newMaxTotalIps").value || "1", 10),
    days: parseInt(document.getElementById("newDays").value || "1", 10),
    note: document.getElementById("newNote").value.trim(),
  };
  const r = await apiAdmin("/api/admin/keys/create", "POST", payload);
  showToast(r.message || "تم");
  if (r.ok) {
    document.getElementById("newCode").value = "";
    refreshAll();
  }
}

async function toggleKey(code) {
  const r = await apiAdmin("/api/admin/keys/toggle", "POST", {code});
  showToast(r.message || "تم");
  refreshAll();
}

async function deleteKey(code) {
  if (!confirm(`هل أنت متأكد من حذف الرمز [${code}]؟`)) return;
  const r = await apiAdmin("/api/admin/keys/delete", "POST", {code});
  showToast(r.message || "تم");
  refreshAll();
}

async function banIp() {
  const ip = document.getElementById("banIpInput").value.trim();
  if (!ip) return;
  await quickBan(ip);
  document.getElementById("banIpInput").value = "";
}

async function quickBan(ip) {
  const r = await apiAdmin("/api/admin/ip/ban", "POST", {ip, reason: "حظر يدوي من لوحة Xxmahdipy"});
  showToast(r.message || "تم");
  refreshAll();
}

async function unbanIp(ip) {
  const r = await apiAdmin("/api/admin/ip/unban", "POST", {ip});
  showToast(r.message || "تم");
  refreshAll();
}

async function saveSettings() {
  const r = await apiAdmin("/api/admin/settings", "POST", {
    maintenance_mode: document.getElementById("setMaintenance").value,
    default_threads: document.getElementById("setThreads").value,
    register_interval: document.getElementById("setInterval").value,
    custom_announcement: document.getElementById("setAnnouncement").value,
  });
  showToast(r.message || "تم حفظ الإعدادات");
  refreshAll();
}

async function saveProxies() {
  const proxies_text = document.getElementById("proxiesEditor").value;
  const r = await apiAdmin("/api/admin/proxies", "POST", {proxies_text});
  showToast(r.message || "تم حفظ البروكسيات");
}

async function testVersionApi() {
  const out = document.getElementById("diagOutput");
  out.style.display = "block";
  out.textContent = "جاري فحص سيرفرات BD / IND / ME...";
  const r = await apiAdmin("/api/admin/test_servers");
  out.textContent = JSON.stringify(r.results, null, 2);
}

async function clearAccounts() {
  if (!confirm("مسح جميع الحسابات المسجلة من قاعدة البيانات؟")) return;
  const r = await apiAdmin("/api/admin/accounts/clear", "POST");
  showToast(r.message || "تم");
  refreshAll();
}

async function clearLogs() {
  const r = await apiAdmin("/api/admin/logs/clear", "POST");
  showToast(r.message || "تم");
  refreshAll();
}

function esc(s) {
  return String(s || "").replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
}
function escJs(s) {
  return String(s || "").replace(/\\/g, "\\\\").replace(/'/g, "\\'");
}

refreshAll();
</script>
</body>
</html>
"""


def check_admin_auth() -> bool:
    provided = request.args.get("key") or request.headers.get("X-Admin-Key") or ""
    if not provided and request.is_json:
        provided = (request.get_json(silent=True) or {}).get("key", "")
    return hmac.compare_digest(str(provided), str(ADMIN_KEY))


# ═══════════════════════════════════════════════════════════════
#  ROUTES — PUBLIC & GENERATION ENDPOINTS
# ═══════════════════════════════════════════════════════════════
@app.route("/")
def index():
    st = get_settings()
    return render_template_string(MAIN_HTML, settings=st, default_bio=DEFAULT_BIO)


@app.route("/api/meta")
def api_meta():
    st = get_settings()
    return jsonify({
        "ok": True,
        "brand": BRAND_NAME,
        "ip": get_client_ip(),
        "maintenance_mode": st.get("maintenance_mode", "0"),
        "announcement": st.get("custom_announcement", ""),
    })


@app.route("/api/check_key", methods=["POST"])
def api_check_key():
    data = request.get_json(silent=True) or {}
    code = (data.get("code") or "").strip()
    ip = get_client_ip()
    valid, msg, info = validate_key_for_generation(code, ip, 1)
    return jsonify({"valid": valid, "message": msg, "info": info})


@app.route("/api/generate", methods=["POST"])
def api_generate():
    st = get_settings()
    ip = get_client_ip()
    data = request.get_json(silent=True) or {}

    if st.get("maintenance_mode", "0") == "1":
        return jsonify({"ok": False, "message": "المنصة في وضع الصيانة حالياً. حاول لاحقاً."}), 503

    code = (data.get("code") or "").strip()
    region = str(data.get("region") or DEFAULT_REGION).upper()
    if region not in ("BD", "IND", "ME"):
        region = DEFAULT_REGION

    base_name = (data.get("base_name") or BRAND_NAME).strip() or BRAND_NAME
    bio = data.get("bio") if data.get("bio") is not None else DEFAULT_BIO

    try:
        count = int(data.get("count", 1))
    except Exception:
        count = 1
    count = max(1, min(count, 50))

    try:
        threads = int(data.get("threads", int(st.get("default_threads", 4))))
    except Exception:
        threads = 4
    threads = max(1, min(threads, 16))

    valid, msg, info = validate_key_for_generation(code, ip, count)
    if not valid:
        log_activity("KEY_REJECTED", ip, msg, key_code=code)
        return jsonify({"ok": False, "message": msg}), 403

    vc = check_version(region)
    verified = []
    v_lock = threading.Lock()
    used_names = set()
    name_lock = threading.Lock()
    max_attempts_rounds = 4
    round_idx = 0

    while len(verified) < count and round_idx < max_attempts_rounds:
        round_idx += 1
        needed = count - len(verified)
        guests = []
        g_lock = threading.Lock()
        g_stop = threading.Event()
        p1_workers = min(threads, max(1, needed))

        def p1_worker():
            attempts = 0
            while not g_stop.is_set() and attempts < 8:
                attempts += 1
                g = register_guest_only(region, vc=vc)
                if g:
                    with g_lock:
                        if len(guests) >= needed:
                            g_stop.set()
                            return
                        guests.append(g)
                        if len(guests) >= needed:
                            g_stop.set()
                            return

        with ThreadPoolExecutor(max_workers=p1_workers) as ex:
            for fut in [ex.submit(p1_worker) for _ in range(p1_workers)]:
                fut.result()

        guests = guests[:needed]
        if not guests:
            continue

        def p2_worker(guest):
            res = create_and_setup_account(guest, base_name, bio, used_names, name_lock, region=region, vc=vc)
            if res:
                with v_lock:
                    if len(verified) >= count:
                        return
                    verified.append(res)
                    record_generated_account(code, ip, res)

        with ThreadPoolExecutor(max_workers=min(threads, len(guests))) as ex:
            for fut in [ex.submit(p2_worker, g) for g in guests]:
                fut.result()

    save_to_acc_txt_append_or_sync()
    log_activity("GENERATE_SUCCESS", ip, f"Generated {len(verified)}/{count} accounts on {region}", key_code=code)

    _, _, updated_info = validate_key_for_generation(code, ip, 1)
    remaining_ip = updated_info["remaining_for_ip"] if updated_info else 0

    partial_warning = None
    if len(verified) < count:
        partial_warning = f"تم توليد {len(verified)} من أصل {count} حساب بسبب استجابة السيرفرات الخارجية."

    return jsonify({
        "ok": True,
        "accounts": verified,
        "remaining_for_ip": remaining_ip,
        "partial_warning": partial_warning,
    })


# ═══════════════════════════════════════════════════════════════
#  ROUTES — ADMIN PANEL (/admin_panel?key=Xxmahdi) & APIs
# ═══════════════════════════════════════════════════════════════
@app.route("/admin_panel")
def admin_panel():
    if not check_admin_auth():
        return Response(
            "<h2 style='font-family:sans-serif;text-align:center;margin-top:80px;color:#f43f5e;'>403 — مفتاح الأدمن غير صحيح أو مفقود. استخدم: /admin_panel?key=Xxmahdi</h2>",
            status=403,
        )
    return render_template_string(ADMIN_HTML, admin_key=ADMIN_KEY)


@app.route("/api/admin/dashboard")
def api_admin_dashboard():
    if not check_admin_auth():
        return jsonify({"ok": False, "message": "Unauthorized"}), 403

    now_ts = time.time()
    with _db_lock:
        conn = sqlite3.connect(DB_FILE, check_same_thread=False)
        conn.row_factory = sqlite3.Row

        key_rows = conn.execute("SELECT * FROM access_keys ORDER BY id DESC").fetchall()
        usage_rows = conn.execute("SELECT * FROM key_ip_usage ORDER BY id DESC").fetchall()
        acc_rows = conn.execute("SELECT * FROM generated_accounts ORDER BY id DESC LIMIT 300").fetchall()
        ban_rows = conn.execute("SELECT * FROM banned_ips ORDER BY banned_at DESC").fetchall()
        log_rows = conn.execute("SELECT * FROM activity_logs ORDER BY id DESC LIMIT 200").fetchall()
        total_acc_count = conn.execute("SELECT COUNT(*) FROM generated_accounts").fetchone()[0]
        conn.close()

    usage_by_key = {}
    for u in usage_rows:
        usage_by_key.setdefault(u["key_code"], []).append(dict(u))

    keys_list = []
    active_keys_cnt = 0
    for kr in key_rows:
        kd = dict(kr)
        ulist = usage_by_key.get(kd["code"], [])
        kd["used_ips_count"] = len(ulist)
        kd["used_accounts_count"] = sum(int(x["accounts_generated"]) for x in ulist)
        kd["is_expired"] = now_ts > float(kd["expires_at"])
        kd["expires_at_str"] = datetime.fromtimestamp(float(kd["expires_at"])).strftime("%Y-%m-%d %H:%M")
        if kd["is_active"] and not kd["is_expired"]:
            active_keys_cnt += 1
        keys_list.append(kd)

    distinct_ips = set(u["ip_address"] for u in usage_rows)
    proxies_text = ""
    if os.path.exists(PROXIES_FILE):
        with open(PROXIES_FILE, "r", encoding="utf-8") as f:
            proxies_text = f.read()

    return jsonify({
        "ok": True,
        "kpis": {
            "total_keys": len(keys_list),
            "active_keys": active_keys_cnt,
            "total_accounts": total_acc_count,
            "total_ips": len(distinct_ips),
            "banned_ips": len(ban_rows),
        },
        "keys": keys_list,
        "accounts": [dict(a) for a in acc_rows],
        "ip_usage": [dict(u) for u in usage_rows],
        "banned_ips": [dict(b) for b in ban_rows],
        "logs": [dict(l) for l in log_rows],
        "settings": get_settings(),
        "proxies_text": proxies_text,
    })


@app.route("/api/admin/keys/create", methods=["POST"])
def api_admin_create_key():
    if not check_admin_auth():
        return jsonify({"ok": False, "message": "Unauthorized"}), 403

    data = request.get_json(silent=True) or {}
    code = (data.get("code") or "").strip()
    if not code:
        return jsonify({"ok": False, "message": "يرجى إدخال الرمز أولاً."})

    allowed_ips_limit = max(1, int(data.get("allowed_ips_limit", 1)))
    max_accounts_per_ip = max(1, int(data.get("max_accounts_per_ip", 5)))
    max_total_ips = max(1, int(data.get("max_total_ips", 1)))
    days = max(1, int(data.get("days", 1)))
    note = (data.get("note") or "").strip()
    expires_at = time.time() + (days * 86400)
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with _db_lock:
        conn = sqlite3.connect(DB_FILE, check_same_thread=False)
        try:
            conn.execute(
                """
                INSERT INTO access_keys
                (code, allowed_ips_limit, max_accounts_per_ip, max_total_ips, expires_at, created_at, is_active, note)
                VALUES (?, ?, ?, ?, ?, ?, 1, ?)
                """,
                (code, allowed_ips_limit, max_accounts_per_ip, max_total_ips, expires_at, created_at, note),
            )
            conn.commit()
        except sqlite3.IntegrityError:
            conn.close()
            return jsonify({"ok": False, "message": "هذا الرمز موجود مسبقاً!"})
        conn.close()

    log_activity("KEY_CREATED", get_client_ip(), f"Created key {code} ({days}d, {max_accounts_per_ip}/IP, max {max_total_ips} IPs)", key_code=code)
    return jsonify({"ok": True, "message": f"تم إنشاء الرمز [{code}] بنجاح!"})


@app.route("/api/admin/keys/toggle", methods=["POST"])
def api_admin_toggle_key():
    if not check_admin_auth():
        return jsonify({"ok": False, "message": "Unauthorized"}), 403
    code = ((request.get_json(silent=True) or {}).get("code") or "").strip()
    with _db_lock:
        conn = sqlite3.connect(DB_FILE, check_same_thread=False)
        conn.execute("UPDATE access_keys SET is_active = CASE WHEN is_active = 1 THEN 0 ELSE 1 END WHERE code = ?", (code,))
        conn.commit()
        conn.close()
    return jsonify({"ok": True, "message": f"تم تحديث حالة الرمز [{code}]."})


@app.route("/api/admin/keys/delete", methods=["POST"])
def api_admin_delete_key():
    if not check_admin_auth():
        return jsonify({"ok": False, "message": "Unauthorized"}), 403
    code = ((request.get_json(silent=True) or {}).get("code") or "").strip()
    with _db_lock:
        conn = sqlite3.connect(DB_FILE, check_same_thread=False)
        conn.execute("DELETE FROM access_keys WHERE code = ?", (code,))
        conn.execute("DELETE FROM key_ip_usage WHERE key_code = ?", (code,))
        conn.commit()
        conn.close()
    return jsonify({"ok": True, "message": f"تم حذف الرمز [{code}]."})


@app.route("/api/admin/ip/ban", methods=["POST"])
def api_admin_ban_ip():
    if not check_admin_auth():
        return jsonify({"ok": False, "message": "Unauthorized"}), 403
    data = request.get_json(silent=True) or {}
    ip = (data.get("ip") or "").strip()
    reason = (data.get("reason") or "Banned by Admin").strip()
    if not ip:
        return jsonify({"ok": False, "message": "أدخل عنوان IP"})
    with _db_lock:
        conn = sqlite3.connect(DB_FILE, check_same_thread=False)
        conn.execute(
            "INSERT OR REPLACE INTO banned_ips (ip_address, reason, banned_at) VALUES (?, ?, ?)",
            (ip, reason, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )
        conn.commit()
        conn.close()
    return jsonify({"ok": True, "message": f"تم حظر IP: {ip}"})


@app.route("/api/admin/ip/unban", methods=["POST"])
def api_admin_unban_ip():
    if not check_admin_auth():
        return jsonify({"ok": False, "message": "Unauthorized"}), 403
    ip = ((request.get_json(silent=True) or {}).get("ip") or "").strip()
    with _db_lock:
        conn = sqlite3.connect(DB_FILE, check_same_thread=False)
        conn.execute("DELETE FROM banned_ips WHERE ip_address = ?", (ip,))
        conn.commit()
        conn.close()
    return jsonify({"ok": True, "message": f"تم فك الحظر عن IP: {ip}"})


@app.route("/api/admin/settings", methods=["POST"])
def api_admin_settings():
    if not check_admin_auth():
        return jsonify({"ok": False, "message": "Unauthorized"}), 403
    data = request.get_json(silent=True) or {}
    for k in ("maintenance_mode", "default_threads", "register_interval", "custom_announcement"):
        if k in data:
            update_setting(k, data[k])
    return jsonify({"ok": True, "message": "تم حفظ إعدادات النظام بنجاح."})


@app.route("/api/admin/proxies", methods=["POST"])
def api_admin_proxies():
    if not check_admin_auth():
        return jsonify({"ok": False, "message": "Unauthorized"}), 403
    data = request.get_json(silent=True) or {}
    txt = data.get("proxies_text", "")
    with open(PROXIES_FILE, "w", encoding="utf-8") as f:
        f.write(txt)
    return jsonify({"ok": True, "message": "تم تحديث ملف البروكسيات بنجاح."})


@app.route("/api/admin/test_servers")
def api_admin_test_servers():
    if not check_admin_auth():
        return jsonify({"ok": False, "message": "Unauthorized"}), 403
    res = {}
    for reg in ("BD", "IND", "ME"):
        res[reg] = check_version(reg)
    return jsonify({"ok": True, "results": res})


@app.route("/api/admin/accounts/clear", methods=["POST"])
def api_admin_clear_accounts():
    if not check_admin_auth():
        return jsonify({"ok": False, "message": "Unauthorized"}), 403
    with _db_lock:
        conn = sqlite3.connect(DB_FILE, check_same_thread=False)
        conn.execute("DELETE FROM generated_accounts")
        conn.execute("UPDATE key_ip_usage SET accounts_generated = 0")
        conn.commit()
        conn.close()
    save_to_acc_txt_append_or_sync()
    return jsonify({"ok": True, "message": "تم مسح سجل الحسابات."})


@app.route("/api/admin/logs/clear", methods=["POST"])
def api_admin_clear_logs():
    if not check_admin_auth():
        return jsonify({"ok": False, "message": "Unauthorized"}), 403
    with _db_lock:
        conn = sqlite3.connect(DB_FILE, check_same_thread=False)
        conn.execute("DELETE FROM activity_logs")
        conn.commit()
        conn.close()
    return jsonify({"ok": True, "message": "تم مسح سجل النشاطات."})


@app.route("/admin/export_accounts")
def admin_export_accounts():
    if not check_admin_auth():
        return Response("Unauthorized", status=403)
    save_to_acc_txt_append_or_sync()
    content = ""
    if os.path.exists(ACC_TXT_FILE):
        with open(ACC_TXT_FILE, "r", encoding="utf-8") as f:
            content = f.read()
    return Response(
        content,
        mimetype="text/plain; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=Xxmahdipy_all_accounts.txt"},
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"⚡ {BRAND_NAME} Web Generator running on http://0.0.0.0:{port}")
    print(f"🔑 Admin Panel: http://127.0.0.1:{port}/admin_panel?key={ADMIN_KEY}")
    app.run(host="0.0.0.0", port=port, debug=False, threaded=True)
