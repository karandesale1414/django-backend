import io

from openpyxl import Workbook


def attendance_excel(attendances):
    """Build an .xlsx workbook for a queryset of Attendance rows.

    Returns a BytesIO stream positioned at the start.
    """
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "Attendance"
    worksheet.append(
        [
            "Employee",
            "Employee Code",
            "Date",
            "Check In",
            "Check Out",
            "Status",
            "Late (min)",
            "Overtime (min)",
        ]
    )

    for attendance in attendances.select_related("employee"):
        worksheet.append(
            [
                attendance.employee.name,
                attendance.employee.employee_code,
                attendance.date.isoformat() if attendance.date else "",
                attendance.check_in.strftime("%Y-%m-%d %H:%M")
                if attendance.check_in
                else "",
                attendance.check_out.strftime("%Y-%m-%d %H:%M")
                if attendance.check_out
                else "",
                attendance.status,
                attendance.late_minutes,
                attendance.overtime_minutes,
            ]
        )

    stream = io.BytesIO()
    workbook.save(stream)
    stream.seek(0)
    return stream
