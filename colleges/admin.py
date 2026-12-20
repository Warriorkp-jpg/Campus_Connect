from django.contrib import admin
from .models import College
# Register your models here.

class CollegeAdmin(admin.ModelAdmin):
    list_display = ('name','email_domain' , 'is_active')
    search_fields = ('name','email_domain')
    list_filter = ('is_active',)
    


admin.site.register(College,CollegeAdmin)

    