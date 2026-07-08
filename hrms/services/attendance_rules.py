from datetime import datetime

from django.utils import timezone

from ..models import Attendance, OfficePolicy


def get_active_policy():
    return OfficePolicy.objects.filter(is_active=True).first() or OfficePolicy()


def combine_local(day, clock):
    """Combine a date and time into a timezone-aware datetime in the active tz."""
    naive = datetime.combine(day, clock)
    return timezone.make_aware(naive, timezone.get_current_timezone())


def calculate_attendance(check_in, check_out=None, policy=None):
    """
    Compute attendance status and derived minute counters from punch times.

    Returns a dict with status, late_minutes, overtime_minutes and work_minutes.
    """
    policy = policy or get_active_policy()
    result = {
        "status": Attendance.Status.PRESENT,
        "late_minutes": 0,
        "overtime_minutes": 0,
        "work_minutes": 0,
    }

    if check_in is None:
        result["status"] = Attendance.Status.ABSENT
        return result

    scheduled_start = combine_local(
        timezone.localtime(check_in).date(), policy.office_start
    )
    raw_late = int((check_in - scheduled_start).total_seconds() // 60)
    if raw_late > policy.late_after_minutes:
        result["late_minutes"] = raw_late - policy.late_after_minutes
        result["status"] = Attendance.Status.LATE

    if check_out:
        work_minutes = max(int((check_out - check_in).total_seconds() // 60), 0)
        result["work_minutes"] = work_minutes
        if work_minutes < policy.min_half_day_work_minutes:
            result["status"] = Attendance.Status.HALF_DAY
        if work_minutes > policy.overtime_after_minutes:
            result["overtime_minutes"] = work_minutes - policy.overtime_after_minutes

    return result


def mark_face_attendance(employee):
    """Mark today's attendance for an employee (idempotent for the day)."""
    today = timezone.localdate()
    now = timezone.now()
    attendance, created = Attendance.objects.get_or_create(
        employee=employee,
        date=today,
        defaults={"check_in": now, "source": Attendance.Source.FACE},
    )
    if created:
        calc = calculate_attendance(now)
        attendance.status = calc["status"]
        attendance.late_minutes = calc["late_minutes"]
        attendance.save(update_fields=["status", "late_minutes", "updated_at"])
    return attendance, created


def update_checkout(attendance):
    """Record a check-out and recompute work/overtime minutes."""
    if attendance.check_in and not attendance.check_out:
        attendance.check_out = timezone.now()
        calc = calculate_attendance(attendance.check_in, attendance.check_out)
        attendance.work_minutes = calc["work_minutes"]
        attendance.overtime_minutes = calc["overtime_minutes"]
        if calc["status"] == Attendance.Status.HALF_DAY:
            attendance.status = Attendance.Status.HALF_DAY
        attendance.save()
    return attendance
