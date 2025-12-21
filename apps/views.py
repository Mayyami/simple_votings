from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout

def logout_view(request):
    logout(request)
    return redirect('/')
# Create your views here.

def login(request)L
    return render(request, 'registration/login.html')
