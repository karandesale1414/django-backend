from django.db.models import Sum

from ..models import Attendance


def monthly_attendance_summary(attendances):
    """Summarise a queryset of Attendance rows into per-status counters."""
    return {
        "present": attendances.filter(status=Attendance.Status.PRESENT).count(),
        "absent": attendances.filter(status=Attendance.Status.ABSENT).count(),
        "late": attendances.filter(status=Attendance.Status.LATE).count(),
        "half_day": attendances.filter(status=Attendance.Status.HALF_DAY).count(),
        "total_overtime_minutes": attendances.aggregate(
            total=Sum("overtime_minutes")
        )["total"]
        or 0,
        "total": attendances.count(),
    }
