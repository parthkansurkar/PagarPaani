from django.contrib import admin
from .models import CustomUser, StaffMember, Attendance

# 1. Staff ची माहिती नीट दिसण्यासाठी
class StaffMemberAdmin(admin.ModelAdmin):
    list_display = ('name', 'role', 'monthly_salary', 'owner', 'is_active') # टेबलमध्ये काय दिसावे
    list_filter = ('role', 'is_active')     # उजव्या बाजूला फिल्टर
    search_fields = ('name', 'owner__username') # सर्च बॉक्स

# 2. Attendance ची माहिती नीट दिसण्यासाठी
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('staff', 'date', 'status', 'get_owner')
    list_filter = ('status', 'date')
    search_fields = ('staff__name',)
    
    # स्टाफच्या मालकाचे नाव दाखवण्यासाठी फंक्शन
    def get_owner(self, obj):
        return obj.staff.owner.username
    get_owner.short_description = 'Owner'

# मॉडेल्स रजिस्टर करणे
admin.site.register(CustomUser)
admin.site.register(StaffMember, StaffMemberAdmin)
admin.site.register(Attendance, AttendanceAdmin)
