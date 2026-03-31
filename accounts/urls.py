from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('login/', views.custom_login_view, name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
     path('signup/', views.signup_view, name='signup'),
    path('forgot-password/', views.forgot_password_view, name='forgot_password'),
    path('send-otp/', views.send_otp_view, name='send_otp'),
    path('verify-otp/', views.verify_otp_ajax, name='verify_otp'),
    path('subscription-plans/', views.subscription_plans_view, name='subscription_plans'),
    path('home/', views.home_view, name='home'),
    path('health/', views.health_view, name='health'),
    path('finance/', views.finance_view, name='finance'),
    path('career/', views.career_view, name='career'),
    path('life-timeline/', views.life_timeline_view, name='life_timeline'),
    path('team/', views.team_view, name='team'),
    path('', views.home_view, name='home_root'),
]
