from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MessageViewSet
from . import views

router = DefaultRouter()
router.register(r'messages', MessageViewSet)

urlpatterns = [
    path('api/', include(router.urls)),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('', views.chat_home, name='chat_home'),
]
