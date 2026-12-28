import io

from PIL import Image

from app.core.exceptions import AppError
from app.services.media import process_image, sniff_image_mime


def _jpeg(width: int, height: int, color=(30, 80, 120)) -> bytes:
    image = Image.new("RGB", (width, height), color)
    buf = io.BytesIO()
    image.save(buf, format="JPEG", quality=90)
    return buf.getvalue()


def test_jpeg_is_resized_and_converted():
    raw = _jpeg(2400, 1800)
    processed, thumb, mime, width, height = process_image(raw, "image/jpeg")
    assert mime == "image/jpeg"
    assert sniff_image_mime(processed) == "image/jpeg"
    assert max(width, height) <= 1080
    assert width == 1080
    assert height == 810
    thumb_im = Image.open(io.BytesIO(thumb))
    assert max(thumb_im.size) <= 400


def test_rejects_non_image_bytes():
    try:
        process_image(b"not-an-image", "image/jpeg")
        assert False, "expected error"
    except AppError as exc:
        assert exc.status_code == 400


def test_rejects_oversized_payload():
    huge = b"\xff\xd8\xff" + b"0" * (5 * 1024 * 1024 + 10)
    try:
        process_image(huge, "image/jpeg")
        assert False, "expected error"
    except AppError as exc:
        assert exc.code == "file_too_large"
        assert exc.status_code == 413
