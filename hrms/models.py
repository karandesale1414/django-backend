from datetime import time

from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone


class Employee(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="employee_profile",
    )
    employee_code = models.CharField(max_length=30, unique=True)
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    department = models.CharField(max_length=50, blank=True)
    designation = models.CharField(max_length=50, blank=True)
    base_salary = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    photo = models.ImageField(upload_to="employee_photos/", null=True, blank=True)
    face_encoding = models.JSONField(null=True, blank=True)
    join_date = models.DateField(default=timezone.localdate)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.employee_code})"


class OfficePolicy(models.Model):
    name = models.CharField(max_length=100, default="Default Policy")
    office_start = models.TimeField(default=time(9, 30))
    office_end = models.TimeField(default=time(18, 30))
    late_after_minutes = models.IntegerField(default=15)
    min_half_day_work_minutes = models.IntegerField(default=240)
    overtime_after_minutes = models.IntegerField(default=540)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-is_active", "name"]

    def __str__(self):
        return self.name


class Attendance(models.Model):
    class Status(models.TextChoices):
        PRESENT = "PRESENT", "Present"
        ABSENT = "ABSENT", "Absent"
        LATE = "LATE", "Late"
        HALF_DAY = "HALF_DAY", "Half Day"

    class Source(models.TextChoices):
        MANUAL = "MANUAL", "Manual"
        FACE = "FACE", "Face Recognition"
        SYSTEM = "SYSTEM", "System"

    employee = models.ForeignKey(
        Employee, on_delete=models.CASCADE, related_name="attendances"
    )
    date = models.DateField()
    check_in = models.DateTimeField(null=True, blank=True)
    check_out = models.DateTimeField(null=True, blank=True)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PRESENT
    )
    source = models.CharField(
        max_length=20, choices=Source.choices, default=Source.MANUAL
    )
    late_minutes = models.IntegerField(default=0)
    overtime_minutes = models.IntegerField(default=0)
    work_minutes = models.IntegerField(default=0)
    photo = models.ImageField(upload_to="attendance_photos/", null=True, blank=True)
    location = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ["employee", "date"]
        ordering = ["-date", "-check_in"]

    def __str__(self):
        return f"{self.employee.name} - {self.date}"


class Leave(models.Model):
    class Type(models.TextChoices):
        SICK = "SICK", "Sick Leave"
        CASUAL = "CASUAL", "Casual Leave"
        ANNUAL = "ANNUAL", "Annual Leave"
        MATERNITY = "MATERNITY", "Maternity Leave"
        PATERNITY = "PATERNITY", "Paternity Leave"

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"

    employee = models.ForeignKey(
        Employee, on_delete=models.CASCADE, related_name="leaves"
    )
    leave_type = models.CharField(max_length=20, choices=Type.choices)
    from_date = models.DateField()
    to_date = models.DateField()
    reason = models.TextField(blank=True)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING
    )
    reviewed_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.employee.name} - {self.leave_type}"


class SalarySlip(models.Model):
    employee = models.ForeignKey(
        Employee, on_delete=models.CASCADE, related_name="salary_slips"
    )
    month = models.CharField(max_length=7)  # Format: YYYY-MM
    basic_salary = models.DecimalField(max_digits=10, decimal_places=2)
    allowances = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    deductions = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    net_salary = models.DecimalField(max_digits=10, decimal_places=2)
    present_days = models.IntegerField(default=0)
    absent_days = models.IntegerField(default=0)
    late_days = models.IntegerField(default=0)
    pdf_file = models.FileField(upload_to="payslips/", null=True, blank=True)
    generated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ["employee", "month"]
        ordering = ["-month"]

    def __str__(self):
        return f"{self.employee.name} - {self.month}"


class UnknownFaceEvent(models.Model):
    photo = models.ImageField(upload_to="unknown_faces/", null=True, blank=True)
    camera_name = models.CharField(max_length=100, blank=True)
    location = models.CharField(max_length=100, blank=True)
    matched_employee = models.ForeignKey(
        Employee, on_delete=models.SET_NULL, null=True, blank=True
    )
    confidence_score = models.FloatField(null=True, blank=True)
    is_resolved = models.BooleanField(default=False)
    detected_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-detected_at"]

    def __str__(self):
        return f"Unknown Face - {self.detected_at}"
