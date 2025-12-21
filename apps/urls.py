from django.contrib import admin
from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'), # name это имя маршрута для использования в шаблонах
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
]
