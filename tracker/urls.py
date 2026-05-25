from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Main Dashboard
    path('', views.dashboard, name='dashboard'),
    
    # Custom Authentication
    path('login/', views.login_page, name='login'),
    path('signup/', views.signup_page, name='signup'),
    path('logout/', views.logout_view, name='logout'),
    
    # Telegram Login Callback
    path('telegram/callback/', views.telegram_callback, name='telegram_callback'),
    
    # Built-in Password Reset Views
    path('password_reset/', auth_views.PasswordResetView.as_view(
        template_name='tracker/password_reset.html',
        email_template_name='tracker/password_reset_email.html',
        subject_template_name='tracker/password_reset_subject.txt'
    ), name='password_reset'),
    path('password_reset/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='tracker/password_reset_done.html'
    ), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='tracker/password_reset_confirm.html'
    ), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(
        template_name='tracker/password_reset_complete.html'
    ), name='password_reset_complete'),
    
    # APIs
    path('api/map-data/', views.get_map_data, name='get_map_data'),
    path('api/trigger-simulation/', views.trigger_simulation, name='trigger_simulation'),
    path('api/add-truck/', views.add_truck, name='add_truck'),
]
