import logging

from django.conf import settings
from django.core.mail import EmailMessage

logger = logging.getLogger('support')


def send_ticket_emails(ticket) -> bool:
    """
    Notify the support inbox (Gmail SMTP) and optionally send the customer a
    confirmation. Returns True when the inbox notification was delivered.
    Failures are logged, never raised: the ticket is already saved in the DB.
    """
    inbox = settings.SUPPORT_INBOX_EMAIL
    if not inbox:
        logger.warning('SUPPORT_INBOX_EMAIL is not configured; ticket %s saved without email.', ticket.reference)
        return False

    body = (
        f"New support request {ticket.reference}\n\n"
        f"From:      {ticket.name} <{ticket.email}>\n"
        f"Category:  {ticket.get_category_display()}\n"
        f"Platform:  {ticket.platform or '-'}  App version: {ticket.app_version or '-'}\n"
        f"Submitted: {ticket.created_at:%Y-%m-%d %H:%M UTC}\n\n"
        f"Subject: {ticket.subject}\n\n"
        f"{ticket.message}\n\n"
        f"-- Reply to this email to answer the customer directly."
    )
    delivered = False
    try:
        EmailMessage(
            subject=f"[Support {ticket.reference}] {ticket.subject}",
            body=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[inbox],
            reply_to=[ticket.email],
        ).send(fail_silently=False)
        delivered = True
    except Exception:
        logger.exception('Failed to send support notification for %s', ticket.reference)

    if delivered and settings.SUPPORT_SEND_CONFIRMATION:
        try:
            EmailMessage(
                subject=f"We received your request ({ticket.reference})",
                body=(
                    f"Hi {ticket.name},\n\n"
                    f"Thanks for contacting Divine Melodies support. Your reference is {ticket.reference}.\n"
                    f"Our team usually replies within 1-2 business days.\n\n"
                    f"Your message:\n\"{ticket.subject}\"\n\n"
                    f"-- Divine Melodies Support"
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[ticket.email],
                reply_to=[inbox],
            ).send(fail_silently=False)
        except Exception:
            logger.exception('Failed to send confirmation for %s', ticket.reference)

    return delivered
