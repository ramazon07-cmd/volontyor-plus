from django.db.models import F
from .models import PointEvent, User

POINTS={'checkin':10,'winner':25,'debater':15,'referral':5}

def add_points(user, amount, kind, registration=None, note=''):
    User.objects.filter(pk=user.pk).update(points=F('points') + amount)
    user.refresh_from_db(fields=['points'])
    PointEvent.objects.create(user=user, registration=registration, kind=kind, amount=amount, note=note)

def mentor_team_number(user):
    if user.role == 'admin':
        return 1
    mentor_ids=list(User.objects.filter(role='mentor').order_by('joined_at','id').values_list('id', flat=True))
    try: return mentor_ids.index(user.id)+1
    except ValueError: return 1
