from django.contrib import admin

from .models import Attendance, Employee, Leave, OfficePolicy, SalarySlip, UnknownFaceEvent

admin.site.register(Employee)
admin.site.register(OfficePolicy)
admin.site.register(Attendance)
admin.site.register(Leave)
admin.site.register(SalarySlip)
admin.site.register(UnknownFaceEvent)
