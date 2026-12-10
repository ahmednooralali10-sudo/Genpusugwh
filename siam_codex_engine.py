import collections
import concurrent.futures
import hashlib
import hmac
import json
import os
import random
import re
import string
import threading
import time
import uuid
import warnings
from datetime import datetime, timezone

import requests
import urllib3

try:
    from Crypto.Cipher import AES
    from Crypto.Util.Padding import pad
    _HAS_PYCRYPTO = True
except ImportError:
    _HAS_PYCRYPTO = False

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
warnings.filterwarnings("ignore")

LOGIN_HOST = "loginbp.ppmainecoonghj.com"
RELEASE_VERSION = "OB55"
CLIENT_VERSION = "1.134.21"
CLIENT_VERSION_CODE = "2019121269"
LANG = "en"
DEFAULT_BIO = "هلا مهدي\nكيف الحال"

MAX_TIMEOUT_SEC = 300.0
DIRECT_REQ_TIMEOUT = 300.0
PROXY_RACE_TIMEOUT = (6.0, 12.0)
MAX_WORKERS = 100

OUTPUT_FOLDER = "siam_accounts"
WORKING_PROXY_FILE = os.path.join(OUTPUT_FOLDER, "working_proxies.txt")

HKEY = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"
xK = b"Yg&tc%DEuh6%Zc^8"
xV = b"6oyZDr22E3ychjM%"
MSDK_UA = f"GarenaMSDK/4.0.42(NX809J ;Android 9;en;US;app {CLIENT_VERSION} 2024010012;)"

FIELD22_HEX = (
    "47475245010101008202000048d0c6912766f3f72cedb7201cf7a7098d74888b"
    "9eb4070aec58e1cd29f26559fb3b8d32cc302d17c00fe629c20b94bece7b7586"
    "7df5d2c63ad694fe754b06ca5f200fcc316532ee2d705c69d64e873a976d73f1"
    "bada85dedb1271bfd90f13e6eb1f607b197ea5741550829c40b5b9ab59f305fd"
    "460c462ac2ba9a50561b453053303105b3329e6aef4bf468da4ae276023c26fa"
    "39932d0ec40d874a849550e72f67b2f1e0974f835df6a8b5f3cd886483abd0da"
    "7cbccc6cd4df72aa5b104e63ea2bfeaf7b08d5176d2a9b128b8630468f625392"
    "397e2e43f63969e842f6e2c001c6da1cab2660eacaf8fdbc20520e1316a53840"
    "6c480f3eefae89171f542b6aa5a8da797673764b0b05ac26a31511759cbdad68"
    "26ab621d208e0cf5282a76eb8453f8f768fd8d52dd408d64c0063149605de6af"
    "9b34bdf22202ea8d132cd797bbfb6ac72455000c493b18085957df0144f73b36"
    "b1aec77f8f5ca3c838d1c2b7e065db59df08b0e8b87dc6769a12ed8ed729c5a3"
    "c58468afc6f0c52604a3448b3dbca6a587ccff08bbdcd22e7671699499427421"
    "42f5d2f837bfe97f49c801cad0b2d3fd22101188bd5e1dafeeabc4259abe0c7f2"
    "b96c5ded89eac5843e7cb95177755b6cf63edd6abaccf03fadcb7084988b2c28"
    "d7f3574da8775f6a2de3a429513837ad8319fefa6eb9bfaa1a1a8b06f9d58778"
    "c953ab1fc38b4569879416e65625d15ce233cbfffb2cbd56aeb16e07e05da7a5"
    "2bff20f1d4e11643a328b28105ab74256507f9fccab3bfd0575b4b6fb0fdbeb4"
    "48c9a1e4e780a4dfdabb2b487cd83f42764816d9a6f3e313349b95ce6fb5ca6d"
    "bb60d2f5c3b5157da94c84e2b7ce0e47e5dcbf4d7c146089b104979a5627e4f7"
    "0a0a8d51a9ce358761119e0eb5ec3d2d7fea4f87227f9dfeaeb3a4ccd2b4cd38"
    "caa754c827d45ff0d00d520db11a49fdb6f0b4010203"
)

KEYSTREAM = [
    0x30, 0x30, 0x30, 0x32, 0x30, 0x31, 0x37, 0x30,
    0x30, 0x30, 0x30, 0x30, 0x32, 0x30, 0x31, 0x37,
    0x30, 0x30, 0x30, 0x30, 0x30, 0x32, 0x30, 0x31,
    0x37, 0x30, 0x30, 0x30, 0x30, 0x30, 0x32, 0x30,
]

SUPER_DIGITS = "²³⁴⁵³²⁴⁸"
SUPER_ALL = "⁰¹²³⁴⁵⁶⁷⁸⁹"

RARE_GLYPHS = [
    "卍", "卐", "〤", "丹", "丸", "云", "亗",
    "爻", "龘", "☬", "☯", "⛧", "♛", "◈",
]

RARE_FRAMES = [
    ("卍", "卐"), ("丹", "丹"), ("云", "云"), ("龘", "龘"),
    ("☬", "☬"), ("☯", "☯"), ("⛧", "⛧"), ("◈", "◈"),
]

UNIQUE_STEMS = [
    "SIAM", "OBLIVION", "SERAPH", "TYPHOON", "PHOENIX", "GRIFFIN",
    "WRAITH", "BANSHEE", "CHIMERA", "MANTIS", "JAGUAR", "COBRA",
    "SCX", "SABER", "KATANA", "NINJA", "SENSEI", "SHOGUN",
    "EMPEROR", "WARLORD", "OVERLORD", "MONARCH", "SOVEREIGN", "PARAGON",
    "VANGUARD", "SENTINEL", "PALADIN", "TEMPLAR", "CRUSADER", "GLADIATOR",
    "CENTURION", "SPARTAN", "VIKING", "ASSASSIN", "SORCERER", "WARLOCK",
    "NECRO", "ABYSS", "INFERNO", "PURGATORY", "NIRVANA", "CHAOS",
    "OMEGA", "ALPHA", "SIGMA", "DELTA", "QUANTUM", "NEUTRON",
    "PLASMA", "VOLT", "SURGE", "STORM", "FROST", "EMBER",
    "SIAM_CODEX", "ONYX", "OBSIDIAN", "QUARTZ", "AZURE", "CRIMSON",
]

UNIQUE_TAGS = ["xOP", "xBD", "xFF", "xVIP", "xPRO", "xGOD", "x77", "x99", "x24", "x01"]

SKILL_HOMER = 5506
CLAIM_AVATAR_PAYLOAD = bytes.fromhex("27 D2 78 C5 57 91 4A 29 99 12 90 FC 2D C8 F6 D2")
CHOOSE_PIC_PAYLOAD = bytes.fromhex("9B B7 A3 17 CD 23 52 54 FE D7 1E C2 EB A1 E7 18")

_TLS = threading.local()
_SAVE_LOCK = threading.Lock()
_FAST_POOL = collections.deque(maxlen=10000)
_WORKING_POOL = collections.deque(maxlen=1200)
_SEEN_PROXIES = set()
_SAVED_PROXIES = set()
_POOL_LOCK = threading.Lock()
_HARVESTER_STARTED = False
_STOP_GLOBAL = threading.Event()

try:
    import socks
    HAS_SOCKS = True
except ImportError:
    HAS_SOCKS = False


def _ensure_output_dir():
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)
    return OUTPUT_FOLDER


def _get_session():
    s = getattr(_TLS, "session", None)
    if s is None:
        s = requests.Session()
        s.verify = False
        adapter = requests.adapters.HTTPAdapter(pool_connections=200, pool_maxsize=200, max_retries=0)
        s.mount("https://", adapter)
        s.mount("http://", adapter)
        s.headers.update({"Accept-Encoding": "gzip, deflate", "Connection": "Keep-Alive"})
        _TLS.session = s
    return s


def _normalize_bio(bio_text: str) -> str:
    if not bio_text:
        return ""
    text = str(bio_text).replace("\\n", "\n").replace("\r\n", "\n").replace("\r", "\n")
    lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
    return "\n".join(lines)


def _rand_super(n: int) -> str:
    if n <= 0:
        return ""
    seed = SUPER_DIGITS if random.random() < 0.7 else SUPER_ALL
    return "".join(random.choice(seed) for _ in range(n))


def generate_stylish_name(custom_base: str = "") -> str:
    allowed = set(string.ascii_letters + string.digits + "_-" + SUPER_ALL)
    clean = "".join(ch for ch in (custom_base or "").strip() if ch in allowed)
    stem = clean[:8].upper() if clean else random.choice(UNIQUE_STEMS)[:8]

    style_mode = random.randint(1, 6)
    if style_mode == 1:
        l_g, r_g = random.choice(RARE_FRAMES)
        core = f"{l_g}{stem[:6]}{r_g}"
        name = f"{core}{_rand_super(12 - len(core))}"
    elif style_mode == 2:
        tag = random.choice(UNIQUE_TAGS)
        core = f"{stem[:6]}{tag}"
        name = f"{core}{_rand_super(12 - len(core))}"
    elif style_mode == 3:
        g = random.choice(RARE_GLYPHS)
        core = f"{g}{stem[:7]}"
        name = f"{core}{_rand_super(12 - len(core))}"
    elif style_mode == 4:
        g = random.choice(RARE_GLYPHS)
        core = f"{stem[:6]}{g}"
        name = f"{core}{_rand_super(12 - len(core))}"
    elif style_mode == 5:
        l_g, r_g = random.choice(RARE_FRAMES)
        num = "".join(random.choices(SUPER_ALL, k=2))
        name = f"{l_g}{stem[:6]}{num}{r_g}"
    else:
        name = f"{stem[:7]}{_rand_super(12 - len(stem[:7]))}"

    return name[:12]


# ==================== PROXY ENGINE ====================
PROXY_SOURCES_SOCKS5 = [
    "https://cdn.jsdelivr.net/gh/proxifly/free-proxy-list@main/proxies/protocols/socks5/data.txt",
    "https://raw.githubusercontent.com/ProxyScrape/free-proxy-list/main/proxy-list/data/socks5.txt",
    "https://raw.githubusercontent.com/TheSpeedX/SOCKS-List/master/socks5.txt",
    "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/socks5.txt",
]

PROXY_SOURCES_SOCKS4 = [
    "https://cdn.jsdelivr.net/gh/proxifly/free-proxy-list@main/proxies/protocols/socks4/data.txt",
    "https://raw.githubusercontent.com/ProxyScrape/free-proxy-list/main/proxy-list/data/socks4.txt",
    "https://raw.githubusercontent.com/TheSpeedX/SOCKS-List/master/socks4.txt",
]

PROXY_SOURCES_HTTP = [
    "https://cdn.jsdelivr.net/gh/proxifly/free-proxy-list@main/proxies/protocols/http/data.txt",
    "https://raw.githubusercontent.com/ProxyScrape/free-proxy-list/main/proxy-list/data/http.txt",
    "https://raw.githubusercontent.com/TheSpeedX/SOCKS-List/master/http.txt",
    "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/http.txt",
]

_IP_PORT_RE = re.compile(r"(\d{1,3}(?:\.\d{1,3}){3}:\d{2,5})")


def save_working_proxy(proxy_url: str):
    if not proxy_url:
        return
    with _POOL_LOCK:
        if proxy_url not in _WORKING_POOL:
            _WORKING_POOL.appendleft(proxy_url)
    with _SAVE_LOCK:
        if proxy_url in _SAVED_PROXIES:
            return
        _SAVED_PROXIES.add(proxy_url)
        _ensure_output_dir()
        try:
            with open(WORKING_PROXY_FILE, "a", encoding="utf-8") as f:
                f.write(proxy_url + "\n")
        except Exception:
            pass


def _tcp_ping_proxy(proxy_url: str, timeout: float = 0.8):
    try:
        host_port = proxy_url.split("://", 1)[-1]
        ip, port_s = host_port.split(":", 1)
        port = int(port_s)
        t0 = time.monotonic()
        import socket
        with socket.create_connection((ip, port), timeout=timeout):
            return time.monotonic() - t0, proxy_url
    except Exception:
        return None


def _scrape_and_rank_proxies(max_raw_check: int = 2000) -> int:
    _ensure_output_dir()
    for fn in (WORKING_PROXY_FILE, "working_proxies.txt", "proxies.txt", os.path.join(OUTPUT_FOLDER, "proxies.txt")):
        if os.path.exists(fn):
            try:
                with open(fn, "r", encoding="utf-8") as f:
                    for line in f:
                        p = line.strip()
                        if not p or ":" not in p:
                            continue
                        full = p if "://" in p else f"http://{p}"
                        with _POOL_LOCK:
                            if full not in _WORKING_POOL:
                                _WORKING_POOL.append(full)
                                _SAVED_PROXIES.add(full)
            except Exception:
                pass

    sources = []
    if HAS_SOCKS:
        sources.extend([("socks5h", u) for u in PROXY_SOURCES_SOCKS5])
        sources.extend([("socks4", u) for u in PROXY_SOURCES_SOCKS4])
    sources.extend([("http", u) for u in PROXY_SOURCES_HTTP])

    raw_found = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=32) as ex:
        def _fetch(item):
            scheme, url = item
            out = []
            try:
                r = requests.get(url, timeout=4.0)
                if r.status_code == 200:
                    for m in _IP_PORT_RE.findall(r.text):
                        out.append(f"{scheme}://{m}")
            except Exception:
                pass
            return out

        for res in ex.map(_fetch, sources):
            raw_found.extend(res)

    random.shuffle(raw_found)
    candidates = []
    with _POOL_LOCK:
        if len(_SEEN_PROXIES) > 35000:
            _SEEN_PROXIES.clear()
        for p in raw_found:
            if p not in _SEEN_PROXIES:
                _SEEN_PROXIES.add(p)
                candidates.append(p)
                if len(candidates) >= max_raw_check:
                    break

    if not candidates:
        return len(_FAST_POOL) + len(_WORKING_POOL)

    alive = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=250) as ex:
        for res in ex.map(_tcp_ping_proxy, candidates):
            if res is not None:
                alive.append(res)

    alive.sort(key=lambda x: x[0])
    with _POOL_LOCK:
        for _, p in alive:
            _FAST_POOL.append(p)

    return len(_FAST_POOL) + len(_WORKING_POOL)


def start_background_harvester():
    global _HARVESTER_STARTED
    if _HARVESTER_STARTED:
        return
    _HARVESTER_STARTED = True

    def _loop():
        while not _STOP_GLOBAL.is_set():
            try:
                if len(_FAST_POOL) < 600:
                    _scrape_and_rank_proxies(max_raw_check=2000)
            except Exception:
                pass
            time.sleep(2.0)

    threading.Thread(target=_loop, daemon=True).start()


def _pop_fast_batch(batch_size: int = 120):
    batch = []
    with _POOL_LOCK:
        w_take = min(len(_WORKING_POOL), max(10, batch_size // 4))
        for _ in range(w_take):
            p = _WORKING_POOL.popleft()
            _WORKING_POOL.append(p)
            batch.append(p)
        while len(batch) < batch_size and _FAST_POOL:
            batch.append(_FAST_POOL.popleft())
    return batch


def get_engine_stats() -> dict:
    with _POOL_LOCK:
        w_cnt = len(_WORKING_POOL)
        f_cnt = len(_FAST_POOL)
    return {
        "total_pool": w_cnt + f_cnt,
        "working_proxies": w_cnt,
        "fast_pool": f_cnt,
        "has_pycrypto": _HAS_PYCRYPTO,
    }


# ==================== CRYPTO ====================
def _gen_sig(payload: str) -> str:
    return hmac.new(HKEY.encode(), payload.encode(), hashlib.sha256).hexdigest()


_AES_SBOX = (
    0x63,0x7c,0x77,0x7b,0xf2,0x6b,0x6f,0xc5,0x30,0x01,0x67,0x2b,0xfe,0xd7,0xab,0x76,
    0xca,0x82,0xc9,0x7d,0xfa,0x59,0x47,0xf0,0xad,0xd4,0xa2,0xaf,0x9c,0xa4,0x72,0xc0,
    0xb7,0xfd,0x93,0x26,0x36,0x3f,0xf7,0xcc,0x34,0xa5,0xe5,0xf1,0x71,0xd8,0x31,0x15,
    0x04,0xc7,0x23,0xc3,0x18,0x96,0x05,0x9a,0x07,0x12,0x80,0xe2,0xeb,0x27,0xb2,0x75,
    0x09,0x83,0x2c,0x1a,0x1b,0x6e,0x5a,0xa0,0x52,0x3b,0xd6,0xb3,0x29,0xe3,0x2f,0x84,
    0x53,0xd1,0x00,0xed,0x20,0xfc,0xb1,0x5b,0x6a,0xcb,0xbe,0x39,0x4a,0x4c,0x58,0xcf,
    0xd0,0xef,0xaa,0xfb,0x43,0x4d,0x33,0x85,0x45,0xf9,0x02,0x7f,0x50,0x3c,0x9f,0xa8,
    0x51,0xa3,0x40,0x8f,0x92,0x9d,0x38,0xf5,0xbc,0xb6,0xda,0x21,0x10,0xff,0xf3,0xd2,
    0xcd,0x0c,0x13,0xec,0x5f,0x97,0x44,0x17,0xc4,0xa7,0x7e,0x3d,0x64,0x5d,0x19,0x73,
    0x60,0x81,0x4f,0xdc,0x22,0x2a,0x90,0x88,0x46,0xee,0xb8,0x14,0xde,0x5e,0x0b,0xdb,
    0xe0,0x32,0x3a,0x0a,0x49,0x06,0x24,0x5c,0xc2,0xd3,0xac,0x62,0x91,0x95,0xe4,0x79,
    0xe7,0xc8,0x37,0x6d,0x8d,0xd5,0x4e,0xa9,0x6c,0x56,0xf4,0xea,0x65,0x7a,0xae,0x08,
    0xba,0x78,0x25,0x2e,0x1c,0xa6,0xb4,0xc6,0xe8,0xdd,0x74,0x1f,0x4b,0xbd,0x8b,0x8a,
    0x70,0x3e,0xb5,0x66,0x48,0x03,0xf6,0x0e,0x61,0x35,0x57,0xb9,0x86,0xc1,0x1d,0x9e,
    0xe1,0xf8,0x98,0x11,0x69,0xd9,0x8e,0x94,0x9b,0x1e,0x87,0xe9,0xce,0x55,0x28,0xdf,
    0x8c,0xa1,0x89,0x0d,0xbf,0xe6,0x42,0x68,0x41,0x99,0x2d,0x0f,0xb0,0x54,0xbb,0x16,
)
_AES_RCON = (0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1b, 0x36)


def _xtime(a: int) -> int:
    return (((a << 1) ^ 0x1B) & 0xFF) if (a & 0x80) else (a << 1)


def _aes_key_expansion(key: bytes):
    w = [list(key[i:i + 4]) for i in range(0, 16, 4)]
    for i in range(4, 44):
        temp = list(w[i - 1])
        if i % 4 == 0:
            temp = [_AES_SBOX[temp[1]] ^ _AES_RCON[i // 4 - 1], _AES_SBOX[temp[2]], _AES_SBOX[temp[3]], _AES_SBOX[temp[0]]]
        w.append([w[i - 4][j] ^ temp[j] for j in range(4)])
    return w


_XK_EXPANDED = _aes_key_expansion(xK)


def _aes_encrypt_block(block: bytes) -> bytes:
    w = _XK_EXPANDED
    s = [[block[r + 4 * c] for c in range(4)] for r in range(4)]
    for c in range(4):
        for r in range(4):
            s[r][c] ^= w[c][r]
    for rnd in range(1, 11):
        for r in range(4):
            for c in range(4):
                s[r][c] = _AES_SBOX[s[r][c]]
        s[1] = s[1][1:] + s[1][:1]
        s[2] = s[2][2:] + s[2][:2]
        s[3] = s[3][3:] + s[3][:3]
        if rnd < 10:
            for c in range(4):
                a0, a1, a2, a3 = s[0][c], s[1][c], s[2][c], s[3][c]
                t = a0 ^ a1 ^ a2 ^ a3
                s[0][c] ^= t ^ _xtime(a0 ^ a1)
                s[1][c] ^= t ^ _xtime(a1 ^ a2)
                s[2][c] ^= t ^ _xtime(a2 ^ a3)
                s[3][c] ^= t ^ _xtime(a3 ^ a0)
        for c in range(4):
            for r in range(4):
                s[r][c] ^= w[4 * rnd + c][r]
    return bytes(s[r][c] for c in range(4) for r in range(4))


def _aes_encrypt(data: bytes) -> bytes:
    if _HAS_PYCRYPTO:
        return AES.new(xK, AES.MODE_CBC, xV).encrypt(pad(data, 16))
    pad_len = 16 - (len(data) % 16)
    padded = data + bytes([pad_len] * pad_len)
    prev = xV
    out = bytearray()
    for i in range(0, len(padded), 16):
        blk = bytes(padded[i + j] ^ prev[j] for j in range(16))
        enc = _aes_encrypt_block(blk)
        out.extend(enc)
        prev = enc
    return bytes(out)


def _encode_varint(n: int) -> bytes:
    if n < 0:
        n &= (1 << 64) - 1
    out = []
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
    for f in sorted(fields):
        v = fields[f]
        if isinstance(v, int):
            out += _encode_varint((f << 3) | 0) + _encode_varint(v)
        elif isinstance(v, (str, bytes)):
            b = v.encode() if isinstance(v, str) else v
            out += _encode_varint((f << 3) | 2) + _encode_varint(len(b)) + b
        elif isinstance(v, dict):
            nested = _proto(v)
            out += _encode_varint((f << 3) | 2) + _encode_varint(len(nested)) + nested
    return bytes(out)


def _first_varint(data: bytes, want: int):
    off = 0
    while off < len(data):
        key = shift = 0
        while True:
            b = data[off]; off += 1
            key |= (b & 0x7F) << shift
            if not (b & 0x80):
                break
            shift += 7
        fn, wt = key >> 3, key & 7
        if wt == 0:
            v = shift = 0
            while True:
                b = data[off]; off += 1
                v |= (b & 0x7F) << shift
                if not (b & 0x80):
                    break
                shift += 7
            if fn == want:
                return v
        elif wt == 2:
            ln = shift = 0
            while True:
                b = data[off]; off += 1
                ln |= (b & 0x7F) << shift
                if not (b & 0x80):
                    break
                shift += 7
            off += ln
        elif wt == 1:
            off += 8
        elif wt == 5:
            off += 4
        else:
            break
    return None


def generate_password() -> str:
    return "".join(random.choices(string.ascii_letters + string.digits, k=32))


def get_server_time():
    now = datetime.now(timezone.utc)
    return int(now.timestamp()), now.strftime("%Y-%m-%d %H:%M:%S")


# ==================== OAUTH / REGISTER ====================
def _try_register_once(proxy_url=None, req_timeout=PROXY_RACE_TIMEOUT):
    sess = _get_session()
    url = "https://100067.connect.garena.com/api/v2/oauth/guest:register"
    password = generate_password()
    body = json.dumps(
        {"app_id": 100067, "client_type": 2, "password": password, "source": 2},
        separators=(",", ":"),
    )
    headers = {
        "User-Agent": MSDK_UA,
        "Authorization": f"Signature {_gen_sig(body)}",
        "Accept": "application/json",
        "Content-Type": "application/json; charset=utf-8",
        "Host": "100067.connect.garena.com",
        "Connection": "Keep-Alive",
    }
    prox = {"http": proxy_url, "https": proxy_url} if proxy_url else None
    r = sess.post(url, headers=headers, data=body, timeout=req_timeout, proxies=prox)
    if r.status_code == 200:
        j = r.json()
        if "data" in j and "uid" in j["data"]:
            return str(j["data"]["uid"]), password, prox, proxy_url
    return None, None, None, None


def guest_register(preferred_proxy=None, deadline_ts=None):
    deadline_ts = deadline_ts or (time.monotonic() + MAX_TIMEOUT_SEC)

    if preferred_proxy and time.monotonic() < deadline_ts:
        try:
            uid, pw, prox, purl = _try_register_once(preferred_proxy, req_timeout=PROXY_RACE_TIMEOUT)
            if uid:
                return uid, pw, prox, purl
        except Exception:
            pass

    if time.monotonic() < deadline_ts:
        try:
            uid, pw, prox, purl = _try_register_once(None, req_timeout=(8.0, 15.0))
            if uid:
                return uid, pw, None, None
        except Exception:
            pass

    while time.monotonic() < deadline_ts and not _STOP_GLOBAL.is_set():
        batch = _pop_fast_batch(120)
        if not batch:
            _scrape_and_rank_proxies(max_raw_check=1500)
            batch = _pop_fast_batch(120)
        if not batch:
            time.sleep(0.25)
            continue

        stop_event = threading.Event()
        result = {}

        def worker(p):
            if stop_event.is_set() or _STOP_GLOBAL.is_set() or time.monotonic() >= deadline_ts:
                return
            try:
                uid, pw, prox, purl = _try_register_once(p, req_timeout=PROXY_RACE_TIMEOUT)
                if uid and not stop_event.is_set():
                    stop_event.set()
                    result["uid"] = uid
                    result["pw"] = pw
                    result["prox"] = prox
                    result["purl"] = purl
            except Exception:
                pass

        with concurrent.futures.ThreadPoolExecutor(max_workers=len(batch)) as ex:
            futures = [ex.submit(worker, p) for p in batch]
            for _ in concurrent.futures.as_completed(futures):
                if stop_event.is_set() or time.monotonic() >= deadline_ts:
                    break

        if "uid" in result:
            save_working_proxy(result["purl"])
            return result["uid"], result["pw"], result["prox"], result["purl"]

    return None, None, None, None


def guest_token(uid: str, password: str, prox=None):
    sess = _get_session()
    url = "https://100067.connect.garena.com/api/v2/oauth/guest/token:grant"
    body = json.dumps(
        {
            "client_id": 100067,
            "client_secret": HKEY,
            "client_type": 2,
            "password": password,
            "response_type": "token",
            "uid": int(uid),
        },
        separators=(",", ":"),
    )
    headers = {
        "User-Agent": MSDK_UA,
        "Accept": "application/json",
        "Content-Type": "application/json; charset=utf-8",
        "Host": "100067.connect.garena.com",
        "Connection": "Keep-Alive",
    }
    for attempt in range(4):
        try:
            use_prox = prox if attempt < 2 else None
            to = (8.0, 15.0) if use_prox else DIRECT_REQ_TIMEOUT
            r = sess.post(url, headers=headers, data=body, timeout=to, proxies=use_prox)
            if r.status_code == 200:
                j = r.json()
                if "data" in j and "access_token" in j["data"]:
                    d = j["data"]
                    return {"access_token": d["access_token"], "open_id": d.get("open_id", "")}
        except Exception:
            pass
    return None


# ==================== MAJOR REGISTER / NEWBIE / PING ====================
def major_register(open_id, access_token, base_name, sync_ts, prox=None):
    sess = _get_session()
    encoded = "".join(chr(ord(c) ^ KEYSTREAM[i % len(KEYSTREAM)]) for i, c in enumerate(open_id))
    headers = {
        "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept": "*/*",
        "X-GA-SV": str(sync_ts),
        "Authorization": "Bearer",
        "X-GA": "v1 1",
        "ReleaseVersion": RELEASE_VERSION,
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Unity-Version": "2018.4.12f1",
        "Host": LOGIN_HOST,
        "Connection": "Keep-Alive",
    }

    for attempt in range(5):
        if attempt == 0:
            nickname = base_name[:12]
        else:
            suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=3))
            nickname = f"{base_name[:9]}{suffix}"

        fields = {
            1: nickname, 2: access_token, 3: open_id, 5: 102000007, 6: 4, 7: 1, 8: 4,
            13: 1, 14: encoded.encode("latin1"), 15: LANG, 16: 1,
            20: CLIENT_VERSION, 21: 1, 22: bytes.fromhex(FIELD22_HEX),
        }
        payload = _aes_encrypt(_proto(fields))
        try:
            use_prox = prox if attempt == 1 else None
            to = (8.0, 15.0) if use_prox else DIRECT_REQ_TIMEOUT
            r = sess.post(f"https://{LOGIN_HOST}/MajorRegister", data=payload, headers=headers, timeout=to, proxies=use_prox)
            if r.status_code == 200:
                aid = _first_varint(r.content, 3)
                if aid:
                    return str(aid), nickname
        except Exception:
            pass
    return None, None


def choose_newbie_choice(access_token, sync_ts, prox=None):
    sess = _get_session()
    headers = {
        "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept": "*/*",
        "X-GA-SV": str(sync_ts),
        "Authorization": f"Bearer {access_token}",
        "X-GA": "v1 1",
        "ReleaseVersion": RELEASE_VERSION,
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Unity-Version": "2018.4.12f1",
        "Host": LOGIN_HOST,
        "Connection": "Keep-Alive",
    }
    payload = _aes_encrypt(_proto({1: 1}))
    for attempt in range(2):
        try:
            use_prox = prox if attempt == 1 else None
            to = (8.0, 15.0) if use_prox else (10.0, 20.0)
            r = sess.post(f"https://{LOGIN_HOST}/ChooseNewbieChoice", data=payload, headers=headers, timeout=to, proxies=use_prox)
            if r.status_code == 200 and r.content:
                return True
        except Exception:
            pass
    return False


def ping_heartbeat(jwt_token, sync_ts, prox=None):
    sess = _get_session()
    headers = {
        "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept": "*/*",
        "X-GA-SV": str(sync_ts),
        "Authorization": f"Bearer {jwt_token}",
        "X-GA": "v1 1",
        "ReleaseVersion": RELEASE_VERSION,
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Unity-Version": "2018.4.12f1",
        "Host": LOGIN_HOST,
    }
    payload = _aes_encrypt(_proto({1: 1}))
    for attempt in range(2):
        try:
            use_prox = prox if attempt == 1 else None
            to = (8.0, 15.0) if use_prox else (10.0, 20.0)
            r = sess.post(f"https://{LOGIN_HOST}/Ping", data=payload, headers=headers, timeout=to, proxies=use_prox)
            if r.status_code == 200:
                return True
        except Exception:
            pass
    return False


# ==================== MAJOR LOGIN ====================
def build_login_payload(access_token, open_id, server_time_str, region):
    dev_uuid = f"Google|{uuid.uuid4()}"
    P = {}
    if region == "IND":
        P[3] = server_time_str; P[4] = "free fire"; P[5] = 1; P[7] = CLIENT_VERSION
        P[8] = "Android OS 14 / API-34 (UP1A.231005.007/E156BXXS6AYD4)"
        P[9] = "Handheld"; P[10] = "airtel"; P[11] = "CarrierDataNetwork"
        P[12] = 2340; P[13] = 1080; P[14] = "295"
        P[15] = "ARM64 FP ASIMD AES | 2200 | 8"; P[16] = 5586
        P[17] = "Mali-G57 MC2"; P[18] = "OpenGL ES 3.2 v1.r38p1"
        P[19] = dev_uuid
        P[20] = f"27.61.{random.randint(1,254)}.{random.randint(1,254)}"
        P[21] = "en"; P[22] = open_id; P[23] = "4"
        P[24] = "Handheld"; P[25] = "samsung SM-A155F"; P[26] = "IND"
        P[29] = access_token; P[30] = 1; P[41] = "airtel"; P[42] = "4G"
        P[57] = "7428b253defc164018c604a1ebbfebdf"
        P[60] = 108009; P[61] = 3859; P[62] = 5023; P[64] = 3987
        P[65] = 108009; P[66] = 3987; P[67] = 108009; P[70] = 4; P[73] = 3
        P[74] = "/data/app/~~OlJmIW-Yzl-44x2WnJP4Nw==/com.garena.game.ffi-_eDk_pQQMiFk1YUeqwJBvQ==/lib/arm64"
        P[76] = 3
        P[77] = "dd9d4c174e0472d34b7fd34bd5924bc9|/data/app/~~OlJmIW-Yzl-44x2WnJP4Nw==/com.garena.game.ffi-_eDk_pQQMiFk1YUeqwJBvQ==/base.apk"
        P[78] = 3; P[79] = 2; P[81] = "64"; P[83] = CLIENT_VERSION_CODE
        P[85] = 3; P[86] = "OpenGLES2"; P[87] = 8191; P[88] = 4
        P[90] = "Coimbatore"; P[91] = "TN"; P[92] = random.randint(5000, 9500); P[93] = "android"
        P[94] = "KqsHT54jON6bxITmlrRyOrXWBqKqZ4BoqPzT/mhtriAfRt2dt7gC8pnAJfj11alcEUA5sD8BshSYQhxXT9RFmU6YzcI1FKK4MwxJcF4+kvelPD1H"
        P[95] = 111207; P[96] = '{"cur_rate":null,"support_etc2":false}'
        P[97] = 1; P[99] = "4"; P[100] = "4"; P[102] = _proto({8: 3602980918476556118})
        P[104] = 11921; P[105] = 1
        P[106] = "https://dl-tata.freefireind.in/live/ABHotUpdates/|https://core-tata.freefireind.in/live/ABHotUpdates/|dff941d41e6e3a9e76f05ed71fdc8d87"
        P[107] = "1.6168622e0868ddbd"
    else:
        P[3] = server_time_str; P[4] = "free fire"; P[5] = 1; P[7] = CLIENT_VERSION
        P[8] = "Android OS 14 / API-34 (UP1A.231005.007/V816.0.15.0.UNQMIXM)"
        P[9] = "Handheld"; P[10] = "Grameenphone"; P[11] = "WIFI"
        P[12] = 1666; P[13] = 750; P[14] = "352"
        P[15] = "ARM64 FP ASIMD AES | 2400 | 8"; P[16] = 5563
        P[17] = "Mali-G57 MC2"; P[18] = "OpenGL ES 3.2 v1.r32p1-01eac0.0a0b917d9265b4c01be9925306306139"
        P[19] = dev_uuid
        P[20] = f"103.{random.randint(4,15)}.{random.randint(1,254)}.{random.randint(1,254)}"
        P[21] = "en"; P[22] = open_id; P[23] = "4"
        P[24] = "Handheld"; P[25] = "Xiaomi 2312DRAABI"; P[26] = "BD"
        P[29] = access_token; P[30] = 1; P[41] = "Grameenphone"; P[42] = "WIFI"
        P[57] = "7428b253defc164018c604a1ebbfebdf"
        P[60] = 109685; P[61] = 58294; P[62] = 797; P[63] = 18000
        P[64] = 58818; P[65] = 109685; P[66] = 58818; P[67] = 109685; P[73] = 2
        P[74] = "/data/app/~~cqQgpdMykLQEM3odipXatw==/com.dts.freefireth-G6e5yOt1dtuXG5Ambhj18g==/lib/arm64"
        P[76] = 1
        P[77] = "b8e0cd5e295eee42f5860d3c86e483dd|/data/app/~~cqQgpdMykLQEM3odipXatw==/com.dts.freefireth-G6e5yOt1dtuXG5Ambhj18g==/base.apk"
        P[78] = 3; P[79] = 2; P[81] = "64"; P[83] = CLIENT_VERSION_CODE
        P[85] = 3; P[86] = "OpenGLES2"; P[87] = 4095; P[88] = 4
        P[90] = "Dhaka"; P[91] = "C"; P[92] = random.randint(5000, 9000); P[93] = "android"
        P[94] = "KqsHT4XbSZhqerDNUhjbS3DxG/4+I62zQU2tZFJN91kBUICAlZ5yujshLKvjlk/KiShfKfis8EeB1PMhFHIodWPncZC4fCHYF3TcTwNj95aWY/S3"
        P[95] = 111207; P[96] = '{"cur_rate":[60,90,120],"support_etc2":false}'
        P[97] = 1; P[98] = 1; P[99] = "4"; P[100] = "4"
        P[102] = _proto({8: 3602980918476556118})
        P[103] = 1; P[104] = 45174; P[105] = 1
        P[106] = "https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|https://core-bs.ggpolarbear.com/live/ABHotUpdates/|a4332cb1c1a84e51dd77441e4856ed5a"
        P[107] = "1.9393e7b8e53e8aeb"
    return _aes_encrypt(_proto(P))


def _parse_major_login_res(raw: bytes):
    if not raw or len(raw) < 20:
        return None
    offsets = [0, 64] + [o for o in range(1, min(128, len(raw))) if o != 64]
    for off in offsets:
        if off >= len(raw):
            continue
        buf = raw[off:]
        pos = 0
        n = len(buf)
        fields = {}
        ok = True
        while pos < n:
            key = shift = 0
            while pos < n:
                b = buf[pos]; pos += 1
                key |= (b & 0x7F) << shift
                if not (b & 0x80):
                    break
                shift += 7
                if shift > 63:
                    ok = False
                    break
            else:
                ok = False
            if not ok or key == 0:
                ok = False
                break
            fn, wt = key >> 3, key & 7
            if fn == 0:
                ok = False
                break
            if wt == 0:
                v = shift = 0
                while pos < n:
                    b = buf[pos]; pos += 1
                    v |= (b & 0x7F) << shift
                    if not (b & 0x80):
                        break
                    shift += 7
                    if shift > 63:
                        ok = False
                        break
                else:
                    ok = False
                if not ok:
                    break
                fields.setdefault(fn, v)
            elif wt == 2:
                ln = shift = 0
                while pos < n:
                    b = buf[pos]; pos += 1
                    ln |= (b & 0x7F) << shift
                    if not (b & 0x80):
                        break
                    shift += 7
                    if shift > 63:
                        ok = False
                        break
                else:
                    ok = False
                if not ok or pos + ln > n:
                    ok = False
                    break
                fields.setdefault(fn, buf[pos:pos + ln])
                pos += ln
            elif wt == 1:
                if pos + 8 > n:
                    ok = False
                    break
                pos += 8
            elif wt == 5:
                if pos + 4 > n:
                    ok = False
                    break
                pos += 4
            else:
                ok = False
                break
        if ok and pos == n and 8 in fields and isinstance(fields[8], bytes):
            try:
                jwt_tok = fields[8].decode("utf-8").strip()
                reg_str = fields.get(2, b"").decode("utf-8", errors="ignore").strip() if isinstance(fields.get(2), bytes) else ""
                url_str = fields.get(10, b"").decode("utf-8", errors="ignore").strip() if isinstance(fields.get(10), bytes) else ""
                acc_num = str(fields.get(1, "")) if isinstance(fields.get(1), int) else ""
                if len(jwt_tok) > 40 and "." in jwt_tok:
                    return {
                        "jwt_token": jwt_tok,
                        "region": reg_str,
                        "server_url": url_str,
                        "account_id": acc_num,
                    }
            except Exception:
                pass
    return None


def major_login(payload, sync_ts, prox=None):
    sess = _get_session()
    headers = {
        "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept": "*/*",
        "Accept-Encoding": "deflate, gzip",
        "X-GA-SV": str(sync_ts),
        "X-GA": "v1 1",
        "ReleaseVersion": RELEASE_VERSION,
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Unity-Version": "2018.4.12f1",
        "Host": LOGIN_HOST,
    }
    for attempt in range(4):
        use_prox = prox if (prox and attempt == 1) else None
        to = (8.0, 15.0) if use_prox else DIRECT_REQ_TIMEOUT
        try:
            r = sess.post(f"https://{LOGIN_HOST}/MajorLogin", headers=headers, data=payload, timeout=to, proxies=use_prox)
            if r.status_code in (200, 201) and r.content:
                parsed = _parse_major_login_res(r.content)
                if parsed and parsed.get("jwt_token"):
                    return parsed
        except Exception:
            pass
    return None


def activate_get_login_data(payload, server_url, jwt_token, sync_ts, prox=None):
    if not (server_url and jwt_token):
        return False
    sess = _get_session()
    url = f"{server_url.rstrip('/')}/GetLoginData"
    host = url.split("://", 1)[-1].split("/", 1)[0] or LOGIN_HOST
    headers = {
        "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept": "*/*",
        "Accept-Encoding": "deflate, gzip",
        "X-GA-SV": str(sync_ts),
        "Authorization": f"Bearer {jwt_token}",
        "X-GA": "v1 1",
        "ReleaseVersion": RELEASE_VERSION,
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Unity-Version": "2018.4.12f1",
        "Host": host,
    }
    for attempt in range(4):
        use_prox = prox if (prox and attempt == 1) else None
        to = (8.0, 15.0) if use_prox else DIRECT_REQ_TIMEOUT
        try:
            r = sess.post(url, headers=headers, data=payload, timeout=to, proxies=use_prox)
            if r.status_code == 200 and r.content and len(r.content) > 20:
                return True
        except Exception:
            pass
    return False


# ==================== BIO & BANNER / AVATAR ====================
def apply_profile_bio_banner(
    jwt_token: str,
    server_url: str,
    sync_ts: int,
    bio_text: str = "",
    set_banner: bool = True,
    prox=None,
):
    """
    تطبيق البايو والبانر/الصورة على الحساب بعد تسجيل الدخول
    باستخدام MajorLogin الحديث وهوست السيرفر المرجع.
    """
    bio_ok = False
    banner_ok = False

    if not jwt_token:
        return bio_ok, banner_ok

    base_url = (server_url or f"https://{LOGIN_HOST}").strip().rstrip("/")
    if not base_url.startswith(("http://", "https://")):
        base_url = "https://" + base_url
    host = base_url.split("://", 1)[-1].split("/", 1)[0] or LOGIN_HOST

    sess = _get_session()
    hdrs = {
        "Host": host,
        "Authorization": f"Bearer {jwt_token}",
        "X-GA": "v1 1",
        "X-GA-SV": str(sync_ts),
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept-Encoding": "deflate, gzip",
        "ReleaseVersion": RELEASE_VERSION,
        "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept": "*/*",
        "X-Unity-Version": "2018.4.12f1",
    }

    if set_banner:
        try:
            _ = sess.post(f"{base_url}/GiveAccountNewbieRoles", headers=hdrs, data=_aes_encrypt(_proto({1: 1})), timeout=12, proxies=prox)
            time.sleep(0.2)
            homer_fields = {
                1: {1: 102000037},
                2: {1: 102000037, 2: 50462976, 3: 414929892933512066, 4: 0},
                6: {1: {1: 1, 2: 102000037, 3: {1: 3, 2: SKILL_HOMER}, 6: "PRESET 1", 7: 1}},
                11: 1,
            }
            _ = sess.post(f"{base_url}/SelectPresetLoadout", headers=hdrs, data=_aes_encrypt(_proto(homer_fields)), timeout=12, proxies=prox)
            ra1 = sess.post(f"{base_url}/ClaimAvatarProficiencyAward", headers=hdrs, data=CLAIM_AVATAR_PAYLOAD, timeout=12, proxies=prox)
            ra2 = sess.post(f"{base_url}/ChooseHeadPic", headers=hdrs, data=CHOOSE_PIC_PAYLOAD, timeout=12, proxies=prox)
            banner_ok = (ra1.status_code == 200 and ra2.status_code == 200)
        except Exception:
            banner_ok = False

    clean_bio = _normalize_bio(bio_text)
    if clean_bio:
        try:
            pb = _aes_encrypt(_proto({2: 17, 8: clean_bio, 9: 1}))
            rb = sess.post(f"{base_url}/UpdateSocialBasicInfo", headers=hdrs, data=pb, timeout=12, proxies=prox)
            bio_ok = (rb.status_code == 200)
        except Exception:
            bio_ok = False

    return bio_ok, banner_ok


# ==================== ACCOUNT STORAGE ====================
def _is_rare_account(acc: dict) -> bool:
    gid = str(acc.get("game_uid", ""))
    luid = str(acc.get("login_uid", ""))
    nick = str(acc.get("nickname", ""))
    for id_val in (gid, luid):
        if re.search(r"(\d)\1\1", id_val):
            return True
        if any(seq in id_val for seq in ("1234", "2345", "3456", "4567", "5678", "6789", "0000", "777", "999")):
            return True
    if any(g in nick for g in ("么", "ツ", "乂", "乡", "★", "✦", "❖")):
        return True
    return False


def _append_json_file(filepath: str, entry: dict):
    data = []
    if os.path.exists(filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, list):
                data = []
        except Exception:
            data = []
    data.append(entry)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def save_account(acc: dict, region: str):
    out_dir = _ensure_output_dir()
    reg_low = str(region or "bd").strip().lower()

    reg_txt = os.path.join(out_dir, f"account_{reg_low}.txt")
    reg_json = os.path.join(out_dir, f"account_{reg_low}.json")
    uid_pass_txt = os.path.join(out_dir, "account_uid_pass.txt")
    activated_json = os.path.join(out_dir, "account_activated.json")
    rare_json = os.path.join(out_dir, "account_rare.json")

    with _SAVE_LOCK:
        _append_json_file(reg_json, acc)
        with open(reg_txt, "a", encoding="utf-8") as f:
            f.write(
                f"Name: {acc['nickname']} | GameUID: {acc['game_uid']} | "
                f"UID: {acc['login_uid']} | Pass: {acc['password']} | "
                f"Server: {acc['server']} | Activated: {acc['activated']} | "
                f"Bio: {acc.get('bio_updated')} | Banner: {acc.get('banner_updated')}\n"
            )
        with open(uid_pass_txt, "a", encoding="utf-8") as f:
            f.write(f"{acc['login_uid']}:{acc['password']}\n")
        if acc.get("activated") or acc.get("jwt_token"):
            _append_json_file(activated_json, acc)
        if _is_rare_account(acc):
            _append_json_file(rare_json, acc)


# ==================== ENGINE ENTRYPOINTS FOR APP ====================
def create_one_account(
    custom_name: str = "",
    region: str = "BD",
    bio_text: str = "",
    set_banner: bool = True,
    preferred_proxy=None,
    on_progress=None,
):
    reg = "IND" if str(region or "BD").strip().upper() == "IND" else "BD"
    t0 = time.monotonic()
    deadline = t0 + MAX_TIMEOUT_SEC
    retry_num = 0

    while time.monotonic() < deadline and not _STOP_GLOBAL.is_set():
        retry_num += 1
        elapsed = round(time.monotonic() - t0, 1)
        try:
            if on_progress:
                on_progress(retry_num, "guest_register", "تسجيل حساب ضيف", elapsed)

            sync_ts, sync_time_str = get_server_time()
            use_pref = preferred_proxy if retry_num == 1 else None
            uid, password, prox, _ = guest_register(preferred_proxy=use_pref, deadline_ts=deadline)
            if not uid:
                time.sleep(0.15)
                continue

            if on_progress:
                on_progress(retry_num, "guest_token", "استخراج توكن الدخول", round(time.monotonic() - t0, 1))

            token_data = guest_token(uid, password, prox)
            if not token_data:
                time.sleep(0.1)
                continue

            open_id = token_data["open_id"]
            access_token = token_data["access_token"]

            if on_progress:
                on_progress(retry_num, "major_register", "إنشاء الحساب وتعيين الاسم", round(time.monotonic() - t0, 1))

            desired_name = generate_stylish_name(custom_name)
            account_id, final_name = major_register(open_id, access_token, desired_name, sync_ts, prox)
            if not account_id:
                time.sleep(0.1)
                continue

            choose_newbie_choice(access_token, sync_ts, prox)

            if on_progress:
                on_progress(retry_num, "major_login", "تنفيذ MajorLogin وتفعيل الحساب", round(time.monotonic() - t0, 1))

            jwt_tok = ""
            srv_url = ""
            real_reg = reg
            activated = False
            for act_try in range(3):
                login_payload = build_login_payload(access_token, open_id, sync_time_str, reg)
                login_res = major_login(login_payload, sync_ts, prox if act_try == 1 else None)
                if login_res and login_res.get("jwt_token"):
                    jwt_tok = login_res["jwt_token"]
                    srv_url = login_res.get("server_url", "")
                    real_reg = login_res.get("region") or reg
                    ping_heartbeat(jwt_tok, sync_ts, prox if act_try == 1 else None)
                    activated = activate_get_login_data(login_payload, srv_url, jwt_tok, sync_ts, prox if act_try == 1 else None)
                    if activated or jwt_tok:
                        break

            bio_ok, banner_ok = False, False
            if jwt_tok and (bio_text or set_banner):
                if on_progress:
                    on_progress(retry_num, "profile_update", "تحديث البايو والبانر", round(time.monotonic() - t0, 1))
                bio_ok, banner_ok = apply_profile_bio_banner(
                    jwt_token=jwt_tok,
                    server_url=srv_url,
                    sync_ts=sync_ts,
                    bio_text=bio_text,
                    set_banner=set_banner,
                    prox=prox,
                )

            account = {
                "nickname": final_name,
                "game_uid": account_id,
                "login_uid": uid,
                "password": password,
                "server": real_reg,
                "activated": activated,
                "jwt_token": jwt_tok,
                "bio": _normalize_bio(bio_text),
                "bio_updated": bio_ok,
                "banner_updated": banner_ok,
                "is_rare": _is_rare_account({"game_uid": account_id, "login_uid": uid, "nickname": final_name}),
                "elapsed_sec": round(time.monotonic() - t0, 2),
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            save_account(account, reg)
            return account
        except Exception:
            time.sleep(0.15)

    return None


def generate_batch(
    count: int = 1,
    custom_name: str = "",
    region: str = "BD",
    bio_text: str = "",
    set_banner: bool = True,
    max_workers: int = 15,
    on_account=None,
    on_progress=None,
):
    start_background_harvester()
    saved_proxies = list(_WORKING_POOL)
    workers = max(1, min(int(max_workers or 15), MAX_WORKERS, max(1, int(count or 1))))
    results = []
    lock = threading.Lock()

    def _task(i):
        pref = saved_proxies[(i - 1) % len(saved_proxies)] if saved_proxies else None
        acc = create_one_account(
            custom_name=custom_name,
            region=region,
            bio_text=bio_text,
            set_banner=set_banner,
            preferred_proxy=pref,
            on_progress=on_progress,
        )
        if acc:
            with lock:
                results.append(acc)
            if on_account:
                on_account(acc)

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(_task, i) for i in range(1, int(count or 1) + 1)]
        for f in concurrent.futures.as_completed(futs):
            try:
                f.result()
            except Exception:
                pass

    return results
