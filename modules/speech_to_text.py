from faster_whisper import WhisperModel
from config import settings

_model = None  # مدل فقط یک‌بار بارگذاری می‌شود


def get_model() -> WhisperModel:
    """مدل Whisper را بار اول بارگذاری می‌کند و دفعه‌های بعد همان را برمی‌گرداند."""
    global _model
    if _model is None:
        _model = WhisperModel(
            settings.WHISPER_MODEL,
            device=settings.WHISPER_DEVICE,
            compute_type=settings.WHISPER_COMPUTE_TYPE,
        )
    return _model


def transcribe(audio_path: str, language: str | None = "fa", on_progress=None) -> tuple[str, str]:
    """
    فایل صوتی را به متن تبدیل می‌کند.
    language: کد زبان جلسه (مثلاً "fa" یا "en")، یا None برای تشخیص خودکار
    on_progress: تابعی که درصد پیشرفت (بین ۰ و ۱) را دریافت می‌کند (اختیاری)
    خروجی: (متن جلسه، کد زبان جلسه)
    """
    model = get_model()
    segments, info = model.transcribe(
        audio_path,
        language=language,
        vad_filter=True,                   # حذف سکوت‌ها
        condition_on_previous_text=False,  # جلوگیری از تکرار
        hotwords=settings.HOTWORDS_FA if language == "fa" else None,
        language_detection_segments=3,     # تشخیص خودکار: بررسی ۹۰ ثانیه اول
    )

    parts = []
    for seg in segments:
        parts.append(seg.text.strip())
        if on_progress and info.duration:
            on_progress(min(seg.end / info.duration, 1.0))

    return " ".join(parts), info.language