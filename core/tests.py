import os
from unittest.mock import patch
from django.test import TestCase
from rest_framework.test import APIClient
from .models import User, Registration

class FlowTests(TestCase):
    def setUp(self):
        self.client=APIClient()

    def auth(self, phone, password):
        r=self.client.post('/api/v1/auth/login/', {'phone':phone,'password':password}, format='json')
        self.assertEqual(r.status_code,200)
        self.client.credentials(HTTP_AUTHORIZATION='Bearer '+r.data['tokens']['access'])

    @patch.dict(os.environ, {'STAFF_ACCESS_CODE':'test-staff-code'})
    def test_full_register_session_checkin_award_flow(self):
        user=self.client.post('/api/v1/auth/register/', {
            'firstName':'Ali','lastName':'Valiyev','region':'Sirdaryo','phone':'+998901112233','password':'secret12'
        }, format='json')
        self.assertEqual(user.status_code,201)

        admin=self.client.post('/api/v1/auth/staff-register/', {
            'firstName':'Admin','lastName':'One','region':'Toshkent shahri','phone':'+998900000001','password':'secret12','role':'admin','accessCode':'test-staff-code'
        }, format='json')
        self.assertEqual(admin.status_code,201)
        self.client.credentials(HTTP_AUTHORIZATION='Bearer '+admin.data['tokens']['access'])
        ses=self.client.post('/api/v1/sessions/', {'title':'Debat #1','date':'2026-09-10','time':'18:00','description':'Test'}, format='json')
        self.assertEqual(ses.status_code,201)

        self.auth('+998901112233','secret12')
        reg=self.client.post(f"/api/v1/sessions/{ses.data['id']}/register/", {}, format='json')
        self.assertEqual(reg.status_code,201)

        mentor=self.client.post('/api/v1/auth/staff-register/', {
            'firstName':'Mentor','lastName':'One','region':'Sirdaryo','phone':'+998900000002','password':'secret12','role':'mentor','accessCode':'test-staff-code'
        }, format='json')
        self.assertEqual(mentor.status_code,201)
        self.client.credentials(HTTP_AUTHORIZATION='Bearer '+mentor.data['tokens']['access'])
        ck=self.client.post('/api/v1/checkin/', {'sessionId':ses.data['id'],'code':reg.data['code']}, format='json')
        self.assertEqual(ck.status_code,200)
        aw=self.client.post('/api/v1/award/', {'sessionId':ses.data['id'],'userId':user.data['user']['id'],'kind':'winner'}, format='json')
        self.assertEqual(aw.status_code,200)

        u=User.objects.get(phone='+998901112233')
        self.assertEqual(u.points,35)
        self.assertEqual(Registration.objects.get(user=u).status,'keldi')
