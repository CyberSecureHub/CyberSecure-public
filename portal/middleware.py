print("MIDDLEWARE FILE LOADED")

from django.shortcuts import redirect

class ForceLoginMiddleware:
    """
    Redirect anonymous users trying to access /portal/* to login page.
    Allows 2FA flow and password reset flow to work without interference.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        # Debug: confirm middleware is running for each request
        print("ForceLoginMiddleware ACTIVE:", request.path)

        path = request.path

        # Allow 2FA page
        if path.startswith("/portal/2fa/"):
            return self.get_response(request)

        # Allow Django's password reset system
        if (
            path.startswith("/accounts/password-reset/") or
            path.startswith("/accounts/reset/")
        ):
            return self.get_response(request)

        # Protect all /portal/* routes
        if path.startswith("/portal/") and not request.user.is_authenticated:
            return redirect("/accounts/login/")

        return self.get_response(request)


