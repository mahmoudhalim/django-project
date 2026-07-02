from django.urls import path
from django.contrib.auth.views import LogoutView
from . import views

app_name = 'accounts'

urlpatterns = [
    path('register/', views.RegistrationView.as_view(), name='register'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('activate/<uidb64>/<token>/', views.ActivateView.as_view(), name='activate'),
    path('activation-sent/', views.ActivationSentView.as_view(), name='activation_sent'),
    path('activation-invalid/', views.ActivationInvalidView.as_view(), name='activation_invalid'),
]
