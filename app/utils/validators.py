from app.core.config import settings

def allowed_file_extension(filename: str) -> bool:
    ext = filename.rsplit(".", 1)[-1].lower()
    return ext in settings.FILE_ALLOWED_EXTENSIONS.split(",")

def max_file_size_bytes() -> int:
    return settings.FILE_MAX_SIZE_MB * 1024 * 1024