"""Face recognition helpers.

The heavy computer-vision stack (``opencv``/``face-recognition``) is optional and
installed via ``requirements-ai.txt``. When it is unavailable the service
degrades gracefully: images are still decoded and stored, employees can register
a reference photo, and unrecognised captures are logged as ``UnknownFaceEvent``
rows for later review. Plugging in a real recognizer only requires implementing
``_match_employee``.
"""

import base64
import binascii

from django.core.files.base import ContentFile

from ..models import Employee, UnknownFaceEvent


def _decode_base64_image(image_base64):
    if not image_base64:
        return None
    if "," in image_base64:
        image_base64 = image_base64.split(",", 1)[1]
    try:
        return base64.b64decode(image_base64, validate=True)
    except (binascii.Error, ValueError):
        return None


def _match_employee(raw_image):
    """Return ``(employee, distance)`` for a recognised face, else ``(None, None)``.

    Default implementation has no embedding backend and never matches. Override
    or extend this when the optional AI dependencies are installed.
    """
    return None, None


def register_employee_face(employee, image_base64):
    """Store a reference photo/encoding for an employee.

    Returns the employee on success or ``None`` if the image is invalid.
    """
    raw = _decode_base64_image(image_base64)
    if raw is None:
        return None
    employee.photo.save(
        f"employee_{employee.pk}.jpg", ContentFile(raw), save=False
    )
    employee.face_encoding = {"registered": True, "size_bytes": len(raw)}
    employee.save(update_fields=["photo", "face_encoding", "updated_at"])
    return employee


def detect_unknown_face(image_base64, camera_name="Unknown Camera"):
    """Identify a face capture.

    Returns ``(Employee, distance)`` when matched, ``(UnknownFaceEvent, distance)``
    when a face is present but unrecognised, and ``(None, None)`` when the image
    cannot be decoded.
    """
    raw = _decode_base64_image(image_base64)
    if raw is None:
        return None, None

    employee, distance = _match_employee(raw)
    if employee is not None:
        return employee, distance

    event = UnknownFaceEvent.objects.create(camera_name=camera_name)
    event.photo.save(
        f"unknown_{event.pk}.jpg", ContentFile(raw), save=True
    )
    return event, distance
