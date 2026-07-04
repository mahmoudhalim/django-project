from django.urls import path
from . import views

app_name = 'donations'

urlpatterns = [
    path('<int:pk>/donate/', views.DonationCreateView.as_view(), name='donate'),
]
