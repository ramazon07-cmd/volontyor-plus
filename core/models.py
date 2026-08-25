import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models

REGIONS = [
    "Toshkent shahri","Toshkent viloyati","Andijon","Farg'ona","Namangan","Samarqand","Buxoro","Xorazm","Qashqadaryo","Surxondaryo","Jizzax","Sirdaryo","Navoiy","Qoraqalpog'iston"
]
ROLE_CHOICES=[('user','Volontyor'),('mentor','Mentor'),('admin','Admin')]

class User(AbstractUser):
    username = models.CharField(max_length=150, unique=True)
    phone = models.CharField(max_length=32, unique=True)
    region = models.CharField(max_length=64)
    role = models.CharField(max_length=16, choices=ROLE_CHOICES, default='user')
    points = models.IntegerField(default=0)
    avatar = models.CharField(max_length=32, blank=True, default='#e8a33d')
    joined_at = models.DateTimeField(auto_now_add=True)
    referred_by = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL, related_name='referrals')
    REQUIRED_FIELDS=['phone','region']

class Session(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=180)
    date = models.DateField()
    time = models.TimeField(null=True, blank=True)
    description = models.TextField(blank=True)
    cover = models.TextField(blank=True)  # prototype: data URL; switch to Cloudinary/S3 for large files
    created_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name='created_sessions')
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering=['date','time','created_at']

class Registration(models.Model):
    STATUS_CHOICES=[('kelmadi','Kutilmoqda'),('keldi','Keldi')]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='registrations')
    session = models.ForeignKey(Session, on_delete=models.CASCADE, related_name='registrations')
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='kelmadi')
    team_id = models.PositiveIntegerField(null=True, blank=True)
    code = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    awarded_winner = models.BooleanField(default=False)
    awarded_debater = models.BooleanField(default=False)
    registered_at = models.DateTimeField(auto_now_add=True)
    checked_in_at = models.DateTimeField(null=True, blank=True)
    checked_in_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name='checkins_done')
    class Meta:
        constraints=[models.UniqueConstraint(fields=['user','session'], name='unique_user_session')]

class PointEvent(models.Model):
    KIND_CHOICES=[('checkin','Check-in'),('winner','Winner'),('debater','Debater'),('referral','Referral'),('manual','Manual')]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='point_events')
    registration = models.ForeignKey(Registration, null=True, blank=True, on_delete=models.SET_NULL, related_name='point_events')
    kind = models.CharField(max_length=16, choices=KIND_CHOICES)
    amount = models.IntegerField()
    note = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
