import io
from calendar import monthrange
from decimal import ROUND_HALF_UP, Decimal

from celery import shared_task
from django.core.files.base import ContentFile
from django.utils import timezone
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from .models import Attendance, Employee, Leave, SalarySlip

TWO_PLACES = Decimal("0.01")


def _money(value):
    return Decimal(value).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def _generate_payslip_pdf(slip):
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    _, height = A4
    y = height - 80

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(72, y, "Salary Slip")
    pdf.setFont("Helvetica", 11)
    y -= 30

    rows = [
        ("Employee", slip.employee.name),
        ("Employee Code", slip.employee.employee_code),
        ("Month", slip.month),
        ("Basic Salary", f"{slip.basic_salary}"),
        ("Allowances", f"{slip.allowances}"),
        ("Deductions", f"{slip.deductions}"),
        ("Net Salary", f"{slip.net_salary}"),
        ("Present Days", str(slip.present_days)),
        ("Absent Days", str(slip.absent_days)),
        ("Late Days", str(slip.late_days)),
    ]
    for label, value in rows:
        pdf.drawString(72, y, f"{label}:")
        pdf.drawString(240, y, str(value))
        y -= 22

    pdf.showPage()
    pdf.save()
    buffer.seek(0)
    slip.pdf_file.save(
        f"payslip_{slip.employee.employee_code}_{slip.month}.pdf",
        ContentFile(buffer.read()),
        save=True,
    )


@shared_task
def generate_salary_for_month(month):
    """Generate (or refresh) salary slips for all active employees for a month."""
    year, month_num = (int(part) for part in month.split("-"))
    total_days = monthrange(year, month_num)[1]
    generated = 0

    for employee in Employee.objects.filter(is_active=True):
        records = Attendance.objects.filter(
            employee=employee, date__year=year, date__month=month_num
        )
        present = records.filter(status=Attendance.Status.PRESENT).count()
        late = records.filter(status=Attendance.Status.LATE).count()
        half = records.filter(status=Attendance.Status.HALF_DAY).count()
        absent = records.filter(status=Attendance.Status.ABSENT).count()

        base = _money(employee.base_salary or 0)
        per_day = base / Decimal(total_days) if total_days else Decimal(0)
        deductions = _money(per_day * Decimal(absent) + per_day * Decimal(half) / 2)
        net = _money(base - deductions)

        slip, _ = SalarySlip.objects.update_or_create(
            employee=employee,
            month=month,
            defaults={
                "basic_salary": base,
                "allowances": _money(0),
                "deductions": deductions,
                "net_salary": net,
                "present_days": present + late,
                "absent_days": absent,
                "late_days": late,
            },
        )
        _generate_payslip_pdf(slip)
        generated += 1

    return {"status": "success", "month": month, "employees": generated}


@shared_task
def daily_absent_calculation():
    """Mark employees with no attendance row for today as absent."""
    today = timezone.localdate()
    marked = 0
    for employee in Employee.objects.filter(is_active=True):
        _, created = Attendance.objects.get_or_create(
            employee=employee,
            date=today,
            defaults={"status": Attendance.Status.ABSENT, "source": Attendance.Source.SYSTEM},
        )
        if created:
            marked += 1
    return {"status": "success", "date": str(today), "marked_absent": marked}


@shared_task
def email_pending_leave_reminders():
    """Placeholder reminder task for pending leave requests."""
    pending = Leave.objects.filter(status=Leave.Status.PENDING).count()
    return {"status": "success", "pending_count": pending}
