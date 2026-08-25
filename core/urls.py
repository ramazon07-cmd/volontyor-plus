from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views
urlpatterns=[
    path('health/',views.health),
    path('auth/register/',views.register),
    path('auth/login/',views.login),
    path('auth/staff-register/',views.staff_register),
    path('auth/refresh/', TokenRefreshView.as_view()),
    path('state/',views.state),
    path('sessions/',views.sessions),
    path('sessions/<uuid:pk>/',views.session_detail),
    path('sessions/<uuid:pk>/register/',views.register_session),
    path('checkin/',views.checkin),
    path('award/',views.award),
]
