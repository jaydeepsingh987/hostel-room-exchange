from django.contrib import admin

from .models import StudentProfile


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "university_id", "phone")
    search_fields = ("user__username", "user__email", "university_id")
