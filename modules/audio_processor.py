import os
from datetime import datetime
from config import settings


def is_allowed(filename: str) -> bool:
    """بررسی می‌کند فرمت فایل جزو فرمت‌های مجاز باشد."""
    if "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in settings.ALLOWED_FORMATS


def save_uploaded_file(file_bytes: bytes, original_name: str) -> str:
    """فایل را با یک اسم یکتا در پوشه uploads ذخیره می‌کند و مسیرش را برمی‌گرداند."""
    if not is_allowed(original_name):
        allowed = "، ".join(settings.ALLOWED_FORMATS)
        raise ValueError(f"فرمت فایل پشتیبانی نمی‌شود. فرمت‌های مجاز: {allowed}")

    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

    ext = original_name.rsplit(".", 1)[1].lower()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(settings.UPLOAD_DIR, f"meeting_{timestamp}.{ext}")

    with open(path, "wb") as f:
        f.write(file_bytes)

    return path