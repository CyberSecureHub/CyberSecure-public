from twilio.rest import Client
from django.conf import settings

def send_sms(to_number, message):
    """
    Sends an SMS message using Twilio.
    Returns the Twilio message SID if successful.
    """
    client = Client(
        settings.TWILIO_ACCOUNT_SID,
        settings.TWILIO_AUTH_TOKEN
    )

    sms = client.messages.create(
        body=message,
        from_=settings.TWILIO_PHONE_NUMBER,
        to=to_number
    )

    return sms.sid
