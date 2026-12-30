"""Small Gemini helper: text, audio, video checks and text to speech.
The key is best kept as a network secret for generativelanguage.googleapis.com (header x-goog-api-key): the cloud proxy adds it and
this program never sees it. Otherwise it is read from GEMINI_API_KEY (a second project's key in GEMINI_API_KEY2 is optional). Never printed.
A ledger (gem_usage.json) counts requests and stops before the free daily limit."""
import base64, json, os, sys, time, wave
import requests

BASE = "https://generativelanguage.googleapis.com/v1beta"
if not any(os.environ.get(n) for n in ("GEMINI_API_KEY", "GEMINI_API_KEY2")):
    os.environ["GEMINI_API_KEY"] = "proxy"  # a placeholder: the proxy puts the saved network secret in its place
KEYS = [n for n in ("GEMINI_API_KEY", "GEMINI_API_KEY2") if os.environ.get(n)]
NO_KEY = ("Gemini did not accept the key. Save it as a network secret for generativelanguage.googleapis.com, header x-goog-api-key "
          "(never in the chat, never in a file), wait a minute and try again.")


def key_ok():
    """a free request that only lists models"""
    try:
        return any(requests.get(f"{BASE}/models?pageSize=1", headers={"x-goog-api-key": os.environ[k]}, timeout=20).status_code == 200 for k in KEYS)
    except requests.exceptions.RequestException:
        return False


# Free-tier limits per key (seen in AI Studio, December 2026; check aistudio.google.com/rate-limit and correct them):
# model -> (requests per minute, requests per day)
LIMITS = {
    "gemini-3.8-flash-tts": (3, 10), "gemini-3.8-flash-lite-tts": (3, 10), "gemini-3.1-flash-tts-preview": (3, 10),
    "gemini-3.8-flash": (5, 20), "gemini-3.6-flash": (5, 20), "gemini-3-flash": (5, 20), "gemini-3.5-flash": (5, 20),
    "gemini-3.1-flash-lite": (15, 500), "gemini-3.5-flash-lite": (15, 500),
}
DEFAULT_LIMIT = (3, 10)
LEDGER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gem_usage.json")
_file_key = {}   # uploaded file uri -> the key that owns it (files belong to one project)


def _pacific_day(ts):
    import datetime, zoneinfo
    return datetime.datetime.fromtimestamp(ts, zoneinfo.ZoneInfo("America/Los_Angeles")).date().isoformat()


def _ledger():
    try:
        return json.load(open(LEDGER))
    except (OSError, ValueError):
        return {"calls": [], "spent": {}}


def _save(led):
    now = time.time()
    led["calls"] = [c for c in led["calls"] if now - c[2] < 2 * 86400]
    json.dump(led, open(LEDGER, "w"))


def _room(led, key, model, now):
    rpm, rpd = LIMITS.get(model, DEFAULT_LIMIT)
    day = _pacific_day(now)
    if led["spent"].get(f"{key}|{model}") == day:
        return None, None  # the server said this key's day is used up
    mine = [c for c in led["calls"] if c[0] == key and c[1] == model]
    today = sum(1 for c in mine if _pacific_day(c[2]) == day)
    if today >= rpd:
        return None, None
    recent = sorted(c[2] for c in mine if now - c[2] < 60)
    if len(recent) >= rpm:
        return False, recent[0] + 61 - now
    return True, 0


def _pick(model, only=None):
    """(key name) with room for one more request now, waiting for a free minute if needed; RuntimeError when every
    key has used its day for this model."""
    while True:
        led, now = _ledger(), time.time()
        waits = []
        for k in ([only] if only else KEYS):
            ok, wait = _room(led, k, model, now)
            if ok:
                led["calls"].append([k, model, now])
                _save(led)
                return k
            if ok is False:
                waits.append(wait)
        if not waits:
            raise RuntimeError(f"daily free limit reached for {model} ; it starts again at midnight Pacific time")
        time.sleep(min(waits) + 0.5)


def usage():
    """Requests today (Pacific day) per key and model, without key values."""
    led, day = _ledger(), _pacific_day(time.time())
    out = {}
    for k, m, t in led["calls"]:
        if _pacific_day(t) == day:
            out[f"{k}:{m}"] = out.get(f"{k}:{m}", 0) + 1
    return out


def _owner(body):
    for c in body.get("contents", []):
        for p in c.get("parts", []):
            uri = (p.get("fileData") or {}).get("fileUri")
            if uri in _file_key:
                return _file_key[uri]
    return None


def call(model, body, timeout=300, tries=4):
    url = f"{BASE}/models/{model}:generateContent"
    only = _owner(body)
    last = None
    for i in range(tries):
        k = _pick(model, only)
        h = {"x-goog-api-key": os.environ[k], "Content-Type": "application/json"}
        try:
            r = requests.post(url, headers=h, json=body, timeout=timeout)
        except requests.exceptions.RequestException as e:
            last = f"conn {e}"[:300]
            time.sleep(5 * (i + 1))
            continue
        if r.status_code == 200:
            return r.json()
        last = f"{r.status_code} {r.text[:600]}"
        if r.status_code == 429 and ("PerDay" in r.text or "per day" in r.text.lower()):
            led = _ledger()
            led["spent"][f"{k}|{model}"] = _pacific_day(time.time())
            _save(led)
            continue
        if r.status_code in (429, 500, 502, 503, 504):
            time.sleep(15 * (i + 1))
            continue
        if r.status_code in (401, 403) or "API key" in r.text:
            raise SystemExit(NO_KEY)
        break
    raise RuntimeError(last)


def save_pcm(b64, path, rate=24000):
    pcm = base64.b64decode(b64)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(pcm)
    return len(pcm) / 2 / rate


def tts(text, voice, path, model="gemini-3.8-flash-tts", language=None, temperature=None):
    sc = {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}
    if language:
        sc["languageCode"] = language
    gc = {"responseModalities": ["AUDIO"], "speechConfig": sc}
    if temperature is not None:
        gc["temperature"] = temperature
    d = call(model, {"contents": [{"parts": [{"text": text}]}], "generationConfig": gc})
    parts = d["candidates"][0]["content"]["parts"]
    p = next(p for p in parts if "inlineData" in p)
    mime = p["inlineData"].get("mimeType", "")
    rate = 24000
    if "rate=" in mime:
        rate = int(mime.split("rate=")[1].split(";")[0])
    return save_pcm(p["inlineData"]["data"], path, rate), d.get("usageMetadata", {})


def upload(path, mime, key=None):
    """Files API resumable upload; returns file uri. Later calls that use the file go to the same key."""
    key = key or KEYS[0]
    KEY = os.environ[key]
    size = os.path.getsize(path)
    r = requests.post("https://generativelanguage.googleapis.com/upload/v1beta/files",
                      headers={"x-goog-api-key": KEY, "X-Goog-Upload-Protocol": "resumable",
                               "X-Goog-Upload-Command": "start", "X-Goog-Upload-Header-Content-Length": str(size),
                               "X-Goog-Upload-Header-Content-Type": mime, "Content-Type": "application/json"},
                      json={"file": {"display_name": os.path.basename(path)}}, timeout=60)
    r.raise_for_status()
    up = r.headers["X-Goog-Upload-URL"]
    with open(path, "rb") as f:
        r = requests.post(up, headers={"Content-Length": str(size), "X-Goog-Upload-Offset": "0",
                                       "X-Goog-Upload-Command": "upload, finalize"}, data=f, timeout=600)
    r.raise_for_status()
    info = r.json()["file"]
    name = info["name"]
    for _ in range(60):
        st = requests.get(f"{BASE}/{name}", headers={"x-goog-api-key": KEY}, timeout=30).json()
        if st.get("state") == "ACTIVE":
            _file_key[st["uri"]] = key
            return st["uri"], st["mimeType"]
        time.sleep(3)
    raise RuntimeError("file not active")


def ask(model, parts, temperature=0.2, json_schema=None, timeout=600, tries=4):
    gc = {"temperature": temperature}
    if json_schema:
        gc["responseMimeType"] = "application/json"
        gc["responseSchema"] = json_schema
    d = call(model, {"contents": [{"parts": parts}], "generationConfig": gc}, timeout=timeout, tries=tries)
    return "".join(p.get("text", "") for p in d["candidates"][0]["content"]["parts"])


def inline_audio(path, mime=None):
    """Inline audio as compact MP3 (smaller request than WAV)."""
    import subprocess, tempfile
    if path.endswith(".wav"):
        tmp = tempfile.mktemp(suffix=".mp3")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-ac", "1", "-b:a", "96k", tmp], check=True)
        path, mime = tmp, "audio/mpeg"
    return {"inlineData": {"mimeType": mime or "audio/mpeg", "data": base64.b64encode(open(path, "rb").read()).decode()}}


def ask_first(models, parts, timeout=75):
    """the first of these models that answers; a busy model must not stop the work"""
    for m in models:
        try: return f"[{m}]\n" + ask(m, parts, timeout=timeout, tries=1)
        except Exception as e: print(m, "did not answer:", str(e)[:120], flush=True)
    raise SystemExit("no model answered: try again in a few minutes")
