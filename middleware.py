from datetime import datetime
from .models import UserStatus

class ActiveUserMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if request.user.is_authenticated:
            status, created = UserStatus.objects.get_or_create(user=request.user)
            status.is_online = True
            status.last_seen = datetime.now()
            status.save()
        return response
