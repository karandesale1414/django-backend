from rest_framework import serializers

from .models import (
    Attendance,
    Employee,
    Leave,
    OfficePolicy,
    SalarySlip,
    UnknownFaceEvent,
)


class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = "__all__"
        read_only_fields = ("user", "face_encoding", "created_at", "updated_at")


class AttendanceSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.name", read_only=True)
    employee_code = serializers.CharField(
        source="employee.employee_code", read_only=True
    )

    class Meta:
        model = Attendance
        fields = "__all__"


class LeaveSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.name", read_only=True)

    class Meta:
        model = Leave
        fields = "__all__"
        read_only_fields = ("reviewed_by", "reviewed_at")


class OfficePolicySerializer(serializers.ModelSerializer):
    class Meta:
        model = OfficePolicy
        fields = "__all__"


class SalarySlipSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.name", read_only=True)

    class Meta:
        model = SalarySlip
        fields = "__all__"
        read_only_fields = ("pdf_file", "generated_at")


class UnknownFaceEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = UnknownFaceEvent
        fields = "__all__"


class FaceScanSerializer(serializers.Serializer):
    image_base64 = serializers.CharField()
    camera_name = serializers.CharField(required=False, default="Unknown Camera")
