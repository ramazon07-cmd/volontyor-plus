from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Session, Registration, PointEvent
@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets=UserAdmin.fieldsets + (('Volontyor+', {'fields':('phone','region','role','points','avatar','referred_by')}),)
    list_display=('username','first_name','last_name','phone','role','region','points','is_active')
admin.site.register(Session)
admin.site.register(Registration)
admin.site.register(PointEvent)
