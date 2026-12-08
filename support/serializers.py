import re

from rest_framework import serializers

from .models import SupportTicket

_CONTROL_CHARS = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]')


def _single_line(value: str) -> str:
    # Strip CR/LF and control chars so values can never inject email headers.
    return _CONTROL_CHARS.sub('', value.replace('\r', ' ').replace('\n', ' ')).strip()


class SupportTicketSerializer(serializers.ModelSerializer):
    # Honeypot: hidden in the app UI. Bots that fill every field get silently dropped.
    website = serializers.CharField(required=False, allow_blank=True, write_only=True, max_length=200)
    reference = serializers.CharField(read_only=True)

    class Meta:
        model = SupportTicket
        fields = [
            'name', 'email', 'category', 'subject', 'message',
            'app_version', 'platform', 'website', 'reference', 'created_at',
        ]
        read_only_fields = ['reference', 'created_at']
        extra_kwargs = {
            'name': {'min_length': 2},
            'subject': {'min_length': 3},
            'message': {'min_length': 10, 'max_length': 5000},
        }

    def validate_name(self, value):
        return _single_line(value)

    def validate_subject(self, value):
        return _single_line(value)

    def validate_app_version(self, value):
        return _single_line(value)[:40]

    def validate_platform(self, value):
        return _single_line(value)[:20]

    def validate_message(self, value):
        value = _CONTROL_CHARS.sub('', value).strip()
        if len(value) < 10:
            raise serializers.ValidationError('Please describe the issue in at least 10 characters.')
        return value

    def create(self, validated_data):
        validated_data.pop('website', None)
        return super().create(validated_data)
