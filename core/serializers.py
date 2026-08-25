import re
from django.utils.html import strip_tags
from rest_framework import serializers
from .models import Session

class SessionWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model=Session
        fields=['id','title','date','time','description','cover']
        read_only_fields=['id']

    def validate_title(self, value):
        value=strip_tags(value).strip()
        if not value: raise serializers.ValidationError('Sarlavha bo‘sh bo‘lishi mumkin emas.')
        return value

    def validate_description(self, value):
        return strip_tags(value or '').strip()

    def validate_cover(self, value):
        if not value: return ''
        if len(value) > 2_000_000:
            raise serializers.ValidationError('Muqova juda katta. 1.5 MB atrofidagi rasm ishlating.')
        if not re.match(r'^data:image/(png|jpeg|jpg|webp|gif);base64,', value, re.I):
            raise serializers.ValidationError('Faqat PNG/JPG/WEBP/GIF rasm qabul qilinadi.')
        return value
