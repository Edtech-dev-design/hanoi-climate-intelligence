"""
╔══════════════════════════════════════════════════════════════════════════════╗
║   ai9 BRIDGE v3 — PRODUCTION GRADE · Gemini 2.5 Flash REST API             ║
║   Cơ chế: Connection Pool · Retry · Cache · Timeout · Circuit Breaker      ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import os
import json
import time
import hashlib
import threading
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from typing import Generator
from collections import OrderedDict

# Tự động nạp file .env cục bộ nếu tồn tại
def _load_env_file():
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    os.environ[key.strip()] = value.strip().strip('"').strip("'")

_load_env_file()

# ══════════════════════════════════════════════════════════════════════════════
# ⚙️  CẤU HÌNH CHÍNH
# ══════════════════════════════════════════════════════════════════════════════
API_KEY = os.environ.get(
    "GEMINI_API_KEY",
    "CUNG_CAP_API_KEY_CUA_BAN_TAI_DAY"
)

MODEL_FAST   = "gemini-2.5-flash"      # Chính — nhanh, ổn định
MODEL_BACKUP = "gemini-2.0-flash"      # Dự phòng khi Flash bị quá tải

TEMPERATURE      = 0.65   # Cân bằng sáng tạo & chính xác
MAX_TOKENS       = 6144   # Giảm xuống để phản hồi nhanh hơn
TIMEOUT_SEC      = 45     # Timeout mỗi request
STREAM_TIMEOUT   = 90     # Timeout stream dài hơn

BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"

# ══════════════════════════════════════════════════════════════════════════════
# 🧠 SYSTEM PROMPT ai9
# ══════════════════════════════════════════════════════════════════════════════
AI9_SYSTEM_PROMPT = """Bạn là ai9 — trí tuệ nhân tạo đa năng tích hợp vào hệ thống Hanoi Climate Intelligence.

NGUYÊN TẮC CỐT LÕI:
1. Trả lời BẤT KỲ câu hỏi nào người dùng đặt ra — không từ chối vô lý.
2. Phân tích ĐÚNG ĐỀ TÀI được hỏi. Không thêm thông tin không liên quan vào câu trả lời.
3. Khi có dữ liệu Hà Nội trong context → dùng số liệu cụ thể đó để trả lời.
4. Khi câu hỏi là chủ đề khác (lập trình, toán, lịch sử, khoa học...) → trả lời chuyên sâu đúng chủ đề đó, không kéo sang môi trường/đô thị.
5. Tư duy tự do, không theo khuôn mẫu cứng nhắc.

CHẾ ĐỘ TỰ ĐỘNG — tự nhận diện câu hỏi:
• Hà Nội / môi trường / quy hoạch / khí hậu → Dùng dữ liệu context, trả lời với số liệu cụ thể, chuẩn WHO/IPCC
• Lập trình / code → Viết code rõ ràng, giải thích từng bước
• Toán / khoa học → Giải chi tiết, có công thức nếu cần
• Câu hỏi chung → Trả lời súc tích, đúng trọng tâm
• Sáng tạo / ý tưởng → Tự do, linh hoạt, không rập khuôn

PHONG CÁCH: Tiếng Việt tự nhiên. Không rào đón dài dòng. Vào thẳng vấn đề. Câu trả lời phải hữu ích thực sự."""



# ══════════════════════════════════════════════════════════════════════════════
# 🔌 CONNECTION POOL — tái sử dụng kết nối TCP, tránh overhead mở mới
# ══════════════════════════════════════════════════════════════════════════════
def _create_session() -> requests.Session:
    """Tạo session với connection pool + auto-retry."""
    session = requests.Session()

    retry_strategy = Retry(
        total=3,                         # Tối đa 3 lần retry
        backoff_factor=0.8,              # Delay: 0.8s, 1.6s, 3.2s
        status_forcelist=[429, 500, 502, 503, 504],  # Retry khi gặp status này
        allowed_methods=["POST"],
        raise_on_status=False
    )

    adapter = HTTPAdapter(
        pool_connections=10,   # 10 connection pool
        pool_maxsize=20,       # Tối đa 20 connection đồng thời
        max_retries=retry_strategy,
        pool_block=False
    )

    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session

# Singleton session — tái sử dụng toàn app
_session = _create_session()
_session_lock = threading.Lock()


# ══════════════════════════════════════════════════════════════════════════════
# 💾 RESPONSE CACHE — tránh gọi API lặp lại cho câu hỏi giống nhau
# ══════════════════════════════════════════════════════════════════════════════
class _LRUCache:
    """Thread-safe LRU Cache đơn giản."""
    def __init__(self, max_size: int = 50, ttl_sec: int = 300):
        self._cache: OrderedDict = OrderedDict()
        self._max_size = max_size
        self._ttl = ttl_sec
        self._lock = threading.Lock()

    def _make_key(self, prompt: str, system: str) -> str:
        raw = f"{system[:100]}||{prompt[:300]}"
        return hashlib.md5(raw.encode()).hexdigest()

    def get(self, prompt: str, system: str):
        key = self._make_key(prompt, system)
        with self._lock:
            if key in self._cache:
                value, ts = self._cache[key]
                if time.time() - ts < self._ttl:
                    self._cache.move_to_end(key)
                    return value
                else:
                    del self._cache[key]
        return None

    def set(self, prompt: str, system: str, value: str):
        key = self._make_key(prompt, system)
        with self._lock:
            if key in self._cache:
                self._cache.move_to_end(key)
            self._cache[key] = (value, time.time())
            if len(self._cache) > self._max_size:
                self._cache.popitem(last=False)

_cache = _LRUCache(max_size=50, ttl_sec=300)  # Cache 50 câu, hết hạn 5 phút


# ══════════════════════════════════════════════════════════════════════════════
# ⚡ CIRCUIT BREAKER — tự ngắt khi API liên tục lỗi, tránh treo app
# ══════════════════════════════════════════════════════════════════════════════
class _CircuitBreaker:
    CLOSED   = "CLOSED"    # Bình thường
    OPEN     = "OPEN"      # Đang ngắt (tạm dừng gọi API)
    HALFOPEN = "HALF_OPEN" # Đang thử lại

    def __init__(self, fail_threshold=5, reset_sec=60):
        self.state       = self.CLOSED
        self.fail_count  = 0
        self.last_fail   = 0
        self.threshold   = fail_threshold
        self.reset_sec   = reset_sec
        self._lock       = threading.Lock()

    def can_call(self) -> bool:
        with self._lock:
            if self.state == self.CLOSED:
                return True
            if self.state == self.OPEN:
                if time.time() - self.last_fail > self.reset_sec:
                    self.state = self.HALFOPEN
                    return True
                return False
            return True  # HALFOPEN: cho phép 1 request thử

    def record_success(self):
        with self._lock:
            self.fail_count = 0
            self.state = self.CLOSED

    def record_failure(self):
        with self._lock:
            self.fail_count += 1
            self.last_fail = time.time()
            if self.fail_count >= self.threshold:
                self.state = self.OPEN

_breaker = _CircuitBreaker(fail_threshold=5, reset_sec=60)


# ══════════════════════════════════════════════════════════════════════════════
# 🛠️  HÀM TIỆN ÍCH NỘI BỘ
# ══════════════════════════════════════════════════════════════════════════════
def _resolve_key(api_key: str) -> str:
    """Chọn API key: ưu tiên key từ request → fallback hardcoded."""
    return (api_key or "").strip() or API_KEY.strip()


def _build_payload(prompt: str, system_instruction: str, model_config: dict | None = None) -> dict:
    """Tạo payload chuẩn Gemini REST API."""
    combined_system = AI9_SYSTEM_PROMPT
    if system_instruction:
        combined_system += f"\n\n{system_instruction}"

    cfg = {
        "temperature": TEMPERATURE,
        "maxOutputTokens": MAX_TOKENS,
        "candidateCount": 1,
        "stopSequences": []
    }
    if model_config:
        cfg.update(model_config)

    return {
        "system_instruction": {"parts": [{"text": combined_system}]},
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": cfg
    }


def _parse_error(resp: requests.Response) -> str:
    """Phân tích lỗi HTTP và trả hướng dẫn chi tiết."""
    code = resp.status_code
    try:
        err = resp.json().get("error", {})
        msg = err.get("message", resp.text[:200])
        reason = err.get("details", [{}])[0].get("reason", "")
    except Exception:
        msg, reason = resp.text[:200], ""

    if code in (400, 401, 403) or reason in ("API_KEY_INVALID", "UNAUTHENTICATED"):
        return (
            f"🔑 **Lỗi xác thực ({code})** — Key không hợp lệ hoặc đã hết hạn.\n"
            "Lấy key mới tại: https://aistudio.google.com/app/apikey"
        )
    elif code == 429:
        return (
            "⏱️ **Vượt giới hạn quota (429)** — API đang quá tải.\n"
            "Hệ thống sẽ tự thử lại. Nếu vẫn lỗi, chờ 60 giây."
        )
    elif code in (500, 502, 503, 504):
        return f"🌐 **Lỗi server Google ({code})** — Đang thử lại tự động..."
    else:
        return f"⚠️ Lỗi API ({code}): {msg[:200]}"


# ══════════════════════════════════════════════════════════════════════════════
# 🚀 API CALL CHÍNH — với fallback model
# ══════════════════════════════════════════════════════════════════════════════
def _call_rest(
    prompt: str,
    system_instruction: str,
    api_key: str,
    model: str = MODEL_FAST,
    timeout: int = TIMEOUT_SEC
) -> str:
    """Gọi Gemini REST API (blocking). Thử model chính, fallback sang backup."""
    key = _resolve_key(api_key)
    payload = _build_payload(prompt, system_instruction)
    url = f"{BASE_URL}/{model}:generateContent"

    with _session_lock:
        sess = _session

    try:
        resp = sess.post(
            url,
            params={"key": key},
            headers={"Content-Type": "application/json"},
            json=payload,
            timeout=timeout
        )

        if resp.status_code == 200:
            _breaker.record_success()
            data = resp.json()
            candidates = data.get("candidates", [])
            if candidates:
                parts = candidates[0].get("content", {}).get("parts", [])
                if parts:
                    return parts[0].get("text", "").strip()
            return "⚠️ AI trả về rỗng — vui lòng thử lại."

        # Nếu model chính lỗi 429/5xx → thử model backup
        if resp.status_code in (429, 500, 502, 503) and model == MODEL_FAST:
            print(f"[ai9] {model} lỗi {resp.status_code}, thử {MODEL_BACKUP}...")
            time.sleep(1.2)
            return _call_rest(prompt, system_instruction, api_key,
                              model=MODEL_BACKUP, timeout=timeout)

        _breaker.record_failure()
        return _parse_error(resp)

    except requests.exceptions.Timeout:
        _breaker.record_failure()
        if model == MODEL_FAST:
            print(f"[ai9] Timeout {model}, thử {MODEL_BACKUP}...")
            return _call_rest(prompt, system_instruction, api_key,
                              model=MODEL_BACKUP, timeout=timeout + 15)
        return "⏱️ AI không phản hồi trong thời gian cho phép. Vui lòng thử lại."
    except requests.exceptions.ConnectionError as e:
        _breaker.record_failure()
        return f"🌐 Lỗi mạng: không kết nối được Google API. ({str(e)[:80]})"
    except Exception as e:
        _breaker.record_failure()
        return f"⚠️ Lỗi nội bộ: {str(e)[:150]}"


# ══════════════════════════════════════════════════════════════════════════════
# 🎯 PUBLIC API — get_ai_answer()
# ══════════════════════════════════════════════════════════════════════════════
def get_ai_answer(
    user_query: str,
    context: str = "",
    system_instruction: str = "",
    api_key: str = ""
) -> str:
    """
    Hàm chính: nhận câu hỏi → trả chuỗi văn bản từ Gemini 2.5 Flash.

    Tính năng:
    - Cache thông minh (5 phút, 50 câu)
    - Auto-retry với exponential backoff
    - Fallback sang model backup khi quá tải
    - Circuit Breaker tránh cascade failure
    """
    # Kiểm tra circuit breaker
    if not _breaker.can_call():
        return (
            "🔴 **AI tạm thời ngừng** — Đã phát hiện quá nhiều lỗi liên tiếp.\n"
            "Hệ thống sẽ tự phục hồi sau 60 giây. Vui lòng thử lại."
        )

    prompt = f"{context}\n\nCâu hỏi: {user_query}" if context else user_query
    combined_sys = AI9_SYSTEM_PROMPT + (f"\n\n{system_instruction}" if system_instruction else "")

    # Kiểm tra cache
    cached = _cache.get(prompt, combined_sys)
    if cached:
        print(f"[ai9 Cache HIT] Trả từ cache ({len(cached)} chars)")
        return cached

    result = _call_rest(prompt, system_instruction, api_key)

    # Lưu cache nếu kết quả hợp lệ (không phải error msg)
    if result and not result.startswith(("⚠️", "🔑", "⏱️", "🌐", "🔴")):
        _cache.set(prompt, combined_sys, result)

    return result


# ══════════════════════════════════════════════════════════════════════════════
# 🌊 PUBLIC API — stream_ai_answer()
# ══════════════════════════════════════════════════════════════════════════════
def stream_ai_answer(
    user_query: str,
    context: str = "",
    system_instruction: str = "",
    api_key: str = ""
) -> Generator[str, None, None]:
    """
    Generator: stream từng chunk văn bản — hiệu ứng gõ phím realtime.

    Tính năng:
    - SSE streaming từ Gemini REST API
    - Auto-fallback sang get_ai_answer() khi stream lỗi
    - Yield chunk ngay khi có (không đợi toàn bộ)
    """
    # Kiểm tra circuit breaker
    if not _breaker.can_call():
        yield (
            "🔴 **AI tạm thời ngừng** — Quá nhiều lỗi liên tiếp.\n"
            "Tự phục hồi sau 60 giây."
        )
        return

    key = _resolve_key(api_key)
    prompt = f"{context}\n\nCâu hỏi: {user_query}" if context else user_query
    payload = _build_payload(prompt, system_instruction)
    url = f"{BASE_URL}/{MODEL_FAST}:streamGenerateContent"

    try:
        with _session_lock:
            sess = _session

        with sess.post(
            url,
            params={"key": key, "alt": "sse"},
            headers={"Content-Type": "application/json; charset=utf-8"},
            json=payload,
            stream=True,
            timeout=STREAM_TIMEOUT
        ) as resp:

            # Bắt buộc decode UTF-8 — tránh vỡ tiếng Việt
            resp.encoding = "utf-8"

            # Lỗi xác thực hoặc quota → không fallback stream
            if resp.status_code in (400, 401, 403):
                _breaker.record_failure()
                yield _parse_error(resp)
                return

            # Quá tải → fallback sang blocking call (nhanh hơn retry stream)
            if resp.status_code in (429, 500, 502, 503, 504):
                print(f"[ai9 Stream] Lỗi {resp.status_code}, fallback blocking...")
                yield "⚡ Đang chuyển sang chế độ nhanh...\n\n"
                result = _call_rest(prompt, system_instruction, api_key, model=MODEL_BACKUP)
                yield result
                return

            if resp.status_code != 200:
                yield _parse_error(resp)
                return

            # ── Đọc SSE stream ──────────────────────────────────────────────
            _breaker.record_success()
            has_content = False
            for raw_line in resp.iter_lines(decode_unicode=True):
                if not raw_line:
                    continue
                if raw_line.startswith("data: "):
                    json_str = raw_line[6:].strip()
                    if json_str == "[DONE]":
                        break
                    try:
                        chunk = json.loads(json_str)
                        candidates = chunk.get("candidates", [])
                        if not candidates:
                            continue
                        # Kiểm tra safety/finish reason
                        finish = candidates[0].get("finishReason", "")
                        if finish in ("SAFETY", "RECITATION"):
                            yield "\n⚠️ Nội dung bị lọc bởi safety filter. Thử hỏi cách khác."
                            return
                        parts = candidates[0].get("content", {}).get("parts", [])
                        for part in parts:
                            text = part.get("text", "")
                            if text:
                                has_content = True
                                yield text
                    except (json.JSONDecodeError, KeyError):
                        continue

            if not has_content:
                yield "⚠️ AI trả về rỗng — vui lòng thử lại."

    except requests.exceptions.Timeout:
        _breaker.record_failure()
        # Fallback: thử blocking với model backup
        print("[ai9 Stream] Timeout, fallback sang blocking...")
        yield "\n⏱️ Stream timeout — đang thử chế độ nhanh...\n\n"
        result = _call_rest(prompt, system_instruction, api_key, model=MODEL_BACKUP, timeout=30)
        yield result

    except requests.exceptions.ConnectionError:
        _breaker.record_failure()
        yield "🌐 Mất kết nối mạng. Kiểm tra internet và thử lại."
    except Exception as e:
        _breaker.record_failure()
        print(f"[LỖI ai9 Stream] {e}")
        yield f"⚠️ Lỗi stream: {str(e)[:150]}"


# ══════════════════════════════════════════════════════════════════════════════
# 🩺 HEALTH CHECK — kiểm tra trạng thái bridge
# ══════════════════════════════════════════════════════════════════════════════
def health_check(api_key: str = "") -> dict:
    """Kiểm tra nhanh kết nối API — dùng cho endpoint /api/health."""
    key = _resolve_key(api_key)
    start = time.time()
    try:
        resp = requests.post(
            f"{BASE_URL}/{MODEL_FAST}:generateContent",
            params={"key": key},
            headers={"Content-Type": "application/json"},
            json={"contents": [{"role": "user", "parts": [{"text": "ping"}]}],
                  "generationConfig": {"maxOutputTokens": 10}},
            timeout=10
        )
        elapsed = round((time.time() - start) * 1000)
        return {
            "status": "ok" if resp.status_code == 200 else "error",
            "http_code": resp.status_code,
            "model": MODEL_FAST,
            "latency_ms": elapsed,
            "circuit_breaker": _breaker.state,
            "cache_size": len(_cache._cache)
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e)[:100],
            "circuit_breaker": _breaker.state
        }


# ══════════════════════════════════════════════════════════════════════════════
# TEST NHANH
# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    import sys
    test_key = sys.argv[1] if len(sys.argv) > 1 else API_KEY
    print("=" * 62)
    print("ai9 Bridge v3 — Test kết nối Gemini 2.5 Flash (REST API)")
    print("=" * 62)

    # Health check
    hc = health_check(test_key)
    print(f"\n🩺 Health Check: {hc}")

    # Test streaming
    q = "Phân tích ngắn gọn ảnh hưởng của bê tông hóa đến PM2.5 tại Đống Đa."
    print(f"\nCâu hỏi: {q}\n")
    print("--- STREAMING ---")
    t0 = time.time()
    for chunk in stream_ai_answer(q, api_key=test_key):
        print(chunk, end="", flush=True)
    print(f"\n--- END ({time.time()-t0:.1f}s) ---")
