from django.contrib.auth import get_user_model
from django.contrib.auth.views import (
    PasswordResetView,
    PasswordResetConfirmView,
    PasswordResetCompleteView,
)
from django.urls import reverse_lazy
from portal.utils import log_password_reset_event, get_client_ip

User = get_user_model()


class LoggedPasswordResetView(PasswordResetView):
    template_name = "registration/password_reset_form.html"
    email_template_name = "registration/password_reset_email.txt"
    subject_template_name = "registration/password_reset_subject.txt"
    success_url = reverse_lazy("password_reset_done")

    def form_valid(self, form):
        email = form.cleaned_data.get("email")
        user = User.objects.filter(email=email).first()

        log_password_reset_event(
            self.request,
            user=user,
            email=email,
            event="request",
        )

        response = super().form_valid(form)

        log_password_reset_event(
            self.request,
            user=user,
            email=email,
            event="email_sent",
        )

        return response


class LoggedPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = "registration/password_reset_confirm.html"
    success_url = reverse_lazy("password_reset_complete")

    def dispatch(self, request, *args, **kwargs):
        user = self.get_user(kwargs.get("uidb64"))
        email = user.email if user else ""

        log_password_reset_event(
            request,
            user=user,
            email=email,
            event="link_opened",
        )

        return super().dispatch(request, *args, **kwargs)


class LoggedPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = "registration/password_reset_complete.html"

    def dispatch(self, request, *args, **kwargs):
        user = getattr(request, "user", None)
        email = user.email if user and user.is_authenticated else ""

        log_password_reset_event(
            request,
            user=user,
            email=email,
            event="completed",
        )

        return super().dispatch(request, *args, **kwargs)
