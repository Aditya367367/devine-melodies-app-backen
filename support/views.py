from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .emails import send_ticket_emails
from .serializers import SupportTicketSerializer


class SupportTicketCreateView(APIView):
    """
    POST /api/support/ : create a customer support ticket and email it to the
    support inbox via SMTP (Gmail). Rate limited by the 'support' scope.
    """
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'support'

    def post(self, request):
        serializer = SupportTicketSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Honeypot tripped: pretend success so bots learn nothing.
        if serializer.validated_data.get('website'):
            return Response({'reference': 'DM-000000', 'email_sent': True}, status=status.HTTP_201_CREATED)

        ticket = serializer.save(ip_address=request.META.get('REMOTE_ADDR'))
        ticket.email_sent = send_ticket_emails(ticket)
        ticket.save(update_fields=['email_sent'])

        return Response(
            {
                'reference': ticket.reference,
                'email_sent': ticket.email_sent,
                'message': 'Thanks! Our support team will get back to you by email.',
            },
            status=status.HTTP_201_CREATED,
        )
