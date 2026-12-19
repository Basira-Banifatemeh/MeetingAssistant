"""
اتصال به سرویس‌های هوش مصنوعی (ChatGPT و Gemini).

مدل‌ها به ترتیب فهرست AI_MODELS در settings.py امتحان می‌شوند.
اگر یکی جواب نداد (شلوغی، قطعی، کلید نامعتبر و...)، سراغ بعدی می‌رود.
"""
from config import settings

TIMEOUT_SECONDS = 300  # حداکثر زمان انتظار برای هر مدل (۵ دقیقه)

_clients = {}  # برای هر سرویس فقط یک‌بار اتصال ساخته می‌شود


def _get_client(provider: str):
    """اتصال به سرویس را بار اول می‌سازد و دفعه‌های بعد همان را برمی‌گرداند."""
    if provider not in _clients:
        if provider == "openai":
            from openai import OpenAI
            _clients[provider] = OpenAI(
                api_key=settings.OPENAI_API_KEY,
                timeout=TIMEOUT_SECONDS,
                max_retries=2,
            )
        elif provider == "gemini":
            from google import genai
            from google.genai import types
            _clients[provider] = genai.Client(
                api_key=settings.GEMINI_API_KEY,
                http_options=types.HttpOptions(timeout=TIMEOUT_SECONDS * 1000),
            )
        else:
            raise ValueError(f"سرویس ناشناخته: {provider}")
    return _clients[provider]


def _has_key(provider: str) -> bool:
    """بررسی می‌کند کلید API این سرویس در فایل .env وجود داشته باشد."""
    keys = {
        "openai": settings.OPENAI_API_KEY,
        "gemini": settings.GEMINI_API_KEY,
    }
    return bool(keys.get(provider))


def _ask_openai(model: str, system_instruction: str, user_text: str) -> str:
    client = _get_client("openai")
    response = client.responses.create(
        model=model,
        instructions=system_instruction,
        input=user_text,
    )
    return response.output_text


def _ask_gemini(model: str, system_instruction: str, user_text: str) -> str:
    from google.genai import types
    client = _get_client("gemini")
    response = client.models.generate_content(
        model=model,
        contents=user_text,
        config=types.GenerateContentConfig(system_instruction=system_instruction),
    )
    return response.text


_ASK = {
    "openai": _ask_openai,
    "gemini": _ask_gemini,
}


def generate(system_instruction: str, user_text: str) -> tuple[str, str]:
    """
    متن را به هوش مصنوعی می‌فرستد و جواب را برمی‌گرداند.
    خروجی: (متن جواب، اسم مدلی که جواب داد)
    """
    problems = []

    for provider, model in settings.AI_MODELS:
        if not _has_key(provider):
            problems.append(f"{model}: کلید API در فایل .env تنظیم نشده")
            continue
        try:
            text = _ASK[provider](model, system_instruction, user_text)
            if text and text.strip():
                return text.strip(), model
            problems.append(f"{model}: پاسخ خالی برگرداند")
        except Exception as e:
            problems.append(f"{model}: {e}")
            print(f"[هشدار] {model} جواب نداد؛ مدل بعدی امتحان می‌شود. ({e})")

    raise RuntimeError(
        "هیچ‌کدام از مدل‌های هوش مصنوعی جواب ندادند:\n" + "\n".join(problems)
    )