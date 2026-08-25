import os, re, uuid
from django.contrib.auth import authenticate
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.html import strip_tags
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, Session, Registration, REGIONS
from .serializers import SessionWriteSerializer
from .services import POINTS, add_points, mentor_team_number

AVATAR_COLORS=["#e8a33d","#c2542c","#1f5c4d","#7a8c3a","#a5642a","#3a6b7a"]

def norm_phone(v):
    v=(v or '').strip()
    return re.sub(r'[^0-9+]','',v)

def tokens_for(user):
    r=RefreshToken.for_user(user)
    return {'refresh':str(r),'access':str(r.access_token)}

def user_json(u, include_phone=False):
    return {'id':str(u.id),'firstName':u.first_name,'lastName':u.last_name,'region':u.region,'phone':u.phone if include_phone else '', 'role':u.role,'points':u.points,'avatar':u.avatar,'joined':int(u.joined_at.timestamp()*1000) if u.joined_at else 0}

def session_json(s):
    return {'id':str(s.id),'title':s.title,'date':s.date.isoformat(),'time':s.time.strftime('%H:%M') if s.time else '', 'description':s.description,'cover':s.cover}

def reg_json(r):
    return {'id':str(r.id),'userId':str(r.user_id),'sessionId':str(r.session_id),'status':r.status,'teamId':r.team_id,'code':str(r.code),'awardedWinner':r.awarded_winner,'awardedDebater':r.awarded_debater}

@api_view(['GET'])
@permission_classes([AllowAny])
def health(request): return Response({'ok':True,'service':'Volontyor+ API'})

@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    d=request.data
    first=strip_tags((d.get('firstName') or '')).strip(); last=strip_tags((d.get('lastName') or '')).strip(); region=d.get('region'); phone=norm_phone(d.get('phone')); password=d.get('password') or ''
    if not all([first,last,region,phone,password]): return Response({'detail':'Ism, familiya, viloyat, telefon va parol majburiy.'}, status=400)
    if region not in REGIONS: return Response({'detail':'Viloyat noto‘g‘ri.'}, status=400)
    if len(password)<6: return Response({'detail':'Parol kamida 6 belgidan iborat bo‘lsin.'}, status=400)
    if User.objects.filter(phone=phone).exists(): return Response({'detail':'Bu telefon raqam bilan profil mavjud.'}, status=400)
    ref=d.get('ref')
    with transaction.atomic():
        ref_user=User.objects.filter(pk=ref).first() if ref else None
        user=User.objects.create_user(username=f'u_{uuid.uuid4().hex}', phone=phone, password=password, first_name=first,last_name=last,region=region,role='user',avatar=AVATAR_COLORS[User.objects.count()%len(AVATAR_COLORS)],referred_by=ref_user)
        if ref_user:
            add_points(ref_user, POINTS['referral'], 'referral', note=f'{first} {last} referral orqali qo‘shildi')
    return Response({'tokens':tokens_for(user),'user':user_json(user)}, status=201)

@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    phone=norm_phone(request.data.get('phone')); password=request.data.get('password') or ''
    u=User.objects.filter(phone=phone).first()
    if not u or not u.check_password(password): return Response({'detail':'Telefon yoki parol noto‘g‘ri.'}, status=401)
    return Response({'tokens':tokens_for(u),'user':user_json(u)})

@api_view(['POST'])
@permission_classes([AllowAny])
def staff_register(request):
    code=request.data.get('accessCode') or ''
    if not os.getenv('STAFF_ACCESS_CODE') or code != os.getenv('STAFF_ACCESS_CODE'):
        return Response({'detail':'Kirish kodi noto‘g‘ri.'}, status=403)
    role=request.data.get('role')
    if role not in ('mentor','admin'): return Response({'detail':'Rol noto‘g‘ri.'}, status=400)
    d=request.data; phone=norm_phone(d.get('phone')); password=d.get('password') or ''
    if User.objects.filter(phone=phone).exists(): return Response({'detail':'Bu telefon raqam band.'}, status=400)
    if not all([d.get('firstName'),d.get('lastName'),d.get('region'),phone,password]): return Response({'detail':'Barcha maydonlarni to‘ldiring.'},status=400)
    if d.get('region') not in REGIONS: return Response({'detail':'Viloyat noto‘g‘ri.'}, status=400)
    if len(password)<6: return Response({'detail':'Parol kamida 6 belgidan iborat bo‘lsin.'}, status=400)
    user=User.objects.create_user(username=f'staff_{uuid.uuid4().hex}',phone=phone,password=password,first_name=strip_tags(d['firstName']).strip(),last_name=strip_tags(d['lastName']).strip(),region=d['region'],role=role,avatar=AVATAR_COLORS[User.objects.count()%len(AVATAR_COLORS)])
    return Response({'tokens':tokens_for(user),'user':user_json(user)}, status=201)

@api_view(['GET'])
@permission_classes([AllowAny])
def state(request):
    users=list(User.objects.all().order_by('-points','joined_at'))
    sessions=Session.objects.all()
    auth=request.user.is_authenticated
    data={'users':[user_json(u, include_phone=(auth and u.id==request.user.id)) for u in users], 'sessions':[session_json(s) for s in sessions], 'registrations':[], 'currentUserId':None}
    if auth:
        data['currentUserId']=str(request.user.id)
        regs=Registration.objects.all() if request.user.role in ('mentor','admin') else Registration.objects.filter(user=request.user)
        data['registrations']=[reg_json(r) for r in regs.select_related('user','session')]
    return Response(data)

@api_view(['GET','POST'])
def sessions(request):
    if request.method=='GET': return Response([session_json(s) for s in Session.objects.all()])
    if not request.user.is_authenticated or request.user.role!='admin': return Response({'detail':'Faqat admin.'},status=403)
    ser=SessionWriteSerializer(data=request.data)
    ser.is_valid(raise_exception=True)
    s=ser.save(created_by=request.user)
    return Response(session_json(s),status=201)

@api_view(['DELETE'])
def session_detail(request, pk):
    if request.user.role!='admin': return Response({'detail':'Faqat admin.'},status=403)
    s=get_object_or_404(Session,pk=pk); s.delete(); return Response(status=204)

@api_view(['POST'])
def register_session(request, pk):
    s=get_object_or_404(Session,pk=pk)
    if request.user.role!='user': return Response({'detail':'Faqat volontyor sessiyaga yoziladi.'},status=403)
    r,created=Registration.objects.get_or_create(user=request.user,session=s)
    return Response(reg_json(r), status=201 if created else 200)

@api_view(['POST'])
def checkin(request):
    if request.user.role not in ('mentor','admin'): return Response({'detail':'Faqat mentor/admin.'},status=403)
    sid=request.data.get('sessionId'); uid=request.data.get('userId'); code=request.data.get('code')
    with transaction.atomic():
        q=Registration.objects.select_for_update().select_related('user','session').filter(session_id=sid)
        r=q.filter(code=code).first() if code else q.filter(user_id=uid).first()
        if not r: return Response({'detail':'Bu foydalanuvchi ushbu sessiyaga ro‘yxatdan o‘tmagan.'},status=404)
        if r.status=='keldi': return Response({'detail':'Allaqachon belgilangan.'},status=409)
        r.status='keldi'; r.team_id=mentor_team_number(request.user); r.checked_in_at=timezone.now(); r.checked_in_by=request.user; r.save(update_fields=['status','team_id','checked_in_at','checked_in_by'])
        add_points(r.user,POINTS['checkin'],'checkin',r,'Sessiyaga check-in')
    return Response(reg_json(r))

@api_view(['POST'])
def award(request):
    if request.user.role not in ('mentor','admin'): return Response({'detail':'Faqat mentor/admin.'},status=403)
    kind=request.data.get('kind')
    if kind not in ('winner','debater'): return Response({'detail':'Nominatsiya noto‘g‘ri.'},status=400)
    with transaction.atomic():
        r=Registration.objects.select_for_update().select_related('user').filter(session_id=request.data.get('sessionId'), user_id=request.data.get('userId')).first()
        if not r: return Response({'detail':'Registration topilmadi.'},status=404)
        field='awarded_winner' if kind=='winner' else 'awarded_debater'
        if getattr(r,field): return Response({'detail':'Bu ball oldin berilgan.'},status=409)
        setattr(r,field,True); r.save(update_fields=[field]); add_points(r.user,POINTS[kind],kind,r,kind)
    return Response(reg_json(r))

