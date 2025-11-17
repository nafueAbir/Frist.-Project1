from rest_framework import viewsets
from rest_framework.parsers import MultiPartParser, FormParser
from .models import Message
from .serializers import MessageSerializer
from .models import UserStatus
from django.utils import timezone

class MessageViewSet(viewsets.ModelViewSet):
    queryset = Message.objects.all().order_by('timestamp')
    serializer_class = MessageSerializer
    parser_classes = (MultiPartParser, FormParser)




from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from .forms import RegisterForm

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('chat_home')
    else:
        form = RegisterForm()
    return render(request, 'register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('chat_home')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')

def chat_home(request):
    if not request.user.is_authenticated:
        return redirect('login')
    users = UserStatus.objects.all()
    return render(request, 'home.html', {'users': users})

def logout_view(request):
    if request.user.is_authenticated:
        status = UserStatus.objects.get(user=request.user)
        status.is_online = False
        status.last_seen = timezone.now()
        status.save()
    logout(request)
    return redirect('login')