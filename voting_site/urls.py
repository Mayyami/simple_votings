from django.contrib import admin
from django.urls import path
from apps import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('create-poll/', views.create_poll, name='create_poll'),
    path('vote-details/<int:poll_id>/', views.voting_page, name='vote-details'),
]
