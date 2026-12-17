"""Secure image validation and private storage abstraction (Supabase Storage & local dev)."""
from io import BytesIO
from pathlib import Path
import uuid
from PIL import Image, UnidentifiedImageError
import requests
from flask import current_app
from werkzeug.utils import secure_filename

ALLOWED_FORMATS = {
    "PNG": ("image/png", "png"),
    "JPEG": ("image/jpeg", "jpg"),
    "WEBP": ("image/webp", "webp"),
}


class StorageError(Exception):
    """Raised when file validation or storage fails."""


def validate_and_sanitize_image(file_storage, max_mb: int) -> tuple[bytes, str, str, str]:
    """
    Validate uploaded image by extension, byte size, and Pillow decoding.
    Re-encodes image to strip EXIF/metadata or embedded payloads.
    Returns: (sanitized_bytes, mime_type, ext, safe_original_filename)
    """
    if file_storage is None or not file_storage.filename:
        raise StorageError("Please choose an image file to upload.")

    original_name = secure_filename(file_storage.filename) or "image"
    raw_bytes = file_storage.read()
    max_bytes = max_mb * 1024 * 1024
    if not raw_bytes:
        raise StorageError("Uploaded file is empty.")
    if len(raw_bytes) > max_bytes:
        raise StorageError(f"Image exceeds the maximum allowed size of {max_mb} MB.")

    try:
        img = Image.open(BytesIO(raw_bytes))
        img.verify()
        img = Image.open(BytesIO(raw_bytes))
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise StorageError("Invalid or corrupted image file. Allowed types: PNG, JPEG, WEBP.") from exc

    fmt = (img.format or "").upper()
    if fmt not in ALLOWED_FORMATS:
        raise StorageError("Unsupported image format. Please upload PNG, JPEG, or WEBP.")

    mime_type, ext = ALLOWED_FORMATS[fmt]

    # Limit extreme image dimensions to prevent decompression bombs
    if img.width > 4096 or img.height > 4096:
        img.thumbnail((2560, 2560), Image.Resampling.LANCZOS)

    out = BytesIO()
    if fmt == "JPEG" and img.mode not in ("RGB", "L"):
        img = img.convert("RGB")
    save_kwargs = {"quality": 88} if fmt in ("JPEG", "WEBP") else {"optimize": True}
    img.save(out, format=fmt, **save_kwargs)
    sanitized = out.getvalue()

    if len(sanitized) > max_bytes:
        raise StorageError(f"Processed image still exceeds {max_mb} MB. Please use a smaller image.")

    return sanitized, mime_type, ext, original_name


def _supabase_headers(content_type: str | None = None) -> dict[str, str]:
    key = current_app.config.get("SUPABASE_SERVICE_ROLE_KEY", "")
    if not key or not current_app.config.get("SUPABASE_URL"):
        raise StorageError("Supabase Storage is not configured in environment variables.")
    headers = {
        "Authorization": f"Bearer {key}",
        "apikey": key,
    }
    if content_type:
        headers["Content-Type"] = content_type
    return headers


def save_private_object(
    bucket: str,
    object_path: str,
    data: bytes,
    mime_type: str,
) -> str:
    """Persist object bytes to Supabase Storage or local private directory."""
    backend = current_app.config.get("STORAGE_BACKEND", "local")
    clean_path = object_path.lstrip("/").replace("..", "")

    if backend == "local":
        base = Path(current_app.config["LOCAL_STORAGE_DIR"]).resolve()
        target = (base / bucket / clean_path).resolve()
        if not str(target).startswith(str(base)):
            raise StorageError("Invalid storage path.")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        return "local"

    if backend == "supabase":
        base_url = current_app.config["SUPABASE_URL"]
        url = f"{base_url}/storage/v1/object/{bucket}/{clean_path}"
        headers = _supabase_headers(mime_type)
        headers["x-upsert"] = "true"
        try:
            resp = requests.post(url, headers=headers, data=data, timeout=15)
            if not (200 <= resp.status_code < 300):
                current_app.logger.error("Supabase upload error %s: %s", resp.status_code, resp.text[:250])
                raise StorageError("Failed to upload image to Supabase Storage.")
        except requests.RequestException as exc:
            current_app.logger.exception("Supabase upload request failed: %s", exc)
            raise StorageError("Unable to reach Supabase Storage.") from exc
        return "supabase"

    raise StorageError(f"Unsupported STORAGE_BACKEND: {backend}")


def read_private_object(backend: str, bucket: str, object_path: str) -> bytes:
    """Read raw bytes from private storage after route-level ownership checks."""
    clean_path = object_path.lstrip("/").replace("..", "")
    if backend == "local":
        base = Path(current_app.config["LOCAL_STORAGE_DIR"]).resolve()
        target = (base / bucket / clean_path).resolve()
        if not str(target).startswith(str(base)) or not target.is_file():
            raise StorageError("Stored file not found.")
        return target.read_bytes()

    if backend == "supabase":
        base_url = current_app.config["SUPABASE_URL"]
        url = f"{base_url}/storage/v1/object/authenticated/{bucket}/{clean_path}"
        headers = _supabase_headers()
        try:
            resp = requests.get(url, headers=headers, timeout=15)
            if resp.status_code != 200:
                raise StorageError("Stored image could not be retrieved from Supabase.")
            return resp.content
        except requests.RequestException as exc:
            raise StorageError("Failed to reach Supabase Storage.") from exc

    raise StorageError(f"Unsupported backend: {backend}")


def delete_private_object(backend: str, bucket: str, object_path: str) -> None:
    """Delete an obsolete stored object cleanly (best-effort)."""
    if not object_path:
        return
    clean_path = object_path.lstrip("/").replace("..", "")
    try:
        if backend == "local":
            base = Path(current_app.config["LOCAL_STORAGE_DIR"]).resolve()
            target = (base / bucket / clean_path).resolve()
            if str(target).startswith(str(base)) and target.is_file():
                target.unlink()
        elif backend == "supabase":
            base_url = current_app.config["SUPABASE_URL"]
            url = f"{base_url}/storage/v1/object/{bucket}/{clean_path}"
            requests.delete(url, headers=_supabase_headers(), timeout=10)
    except Exception:
        current_app.logger.warning("Could not delete old object %s/%s", bucket, clean_path)


def build_object_path(prefix: str, owner_id: int, ext: str) -> str:
    """Generate a unique non-guessable object path scoped to the owner."""
    return f"{prefix}/{owner_id}/{uuid.uuid4().hex}.{ext}"
