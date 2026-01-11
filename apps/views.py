from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout, authenticate, login as auth_login
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.views.decorators.http import require_http_methods

def logout_view(request):
    logout(request)
    return redirect('/') # Перенаправляем на главную страницу после выхода

def login_view(request):
    if request.method == 'POST': 
        form = AuthenticationForm(data=request.POST) # Используем встроенную форму Django для авторизации
        if form.is_valid(): # Если форма валидна
            user = form.get_user() # Получаем пользователя из формы
            auth_login(request, user) # Логиним пользователя
            return redirect('/') # Перенаправляем на главную страницу после успешного входа
    else:
        form = AuthenticationForm() # Создаем пустую форму для GET запроса
    return render(request, 'registration/login.html', {'form': form}) # Рендерим шаблон с формой

def register_view(request): # Регистрация нового пользователя
    if request.method == 'POST': # Если форма отправлена
        form = UserCreationForm(request.POST) # Используем встроенную форму Django для регистрации
        if form.is_valid(): # Если форма валидна 
            user = form.save() # Сохраняем нового пользователя
            auth_login(request, user) # Логиним нового пользователя
            return redirect('/') # Перенаправляем на главную страницу после успешной регистрации
    else:
        form = UserCreationForm() # Создаем пустую форму для GET запроса для регистрации
    return render(request, 'registration/register.html', {'form': form}) # Рендерим шаблон с формой регистрации


from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from .models import Poll, PollVote


@login_required
@require_http_methods(["GET"])
def voting_list(request):
    polls = Poll.objects.all()

    return render(request, 'voting_list.html', {
        'polls': polls
    })


@login_required
@require_http_methods(["GET", "POST"])
def poll_detail(request, poll_id):
    poll = get_object_or_404(Poll, id=poll_id)

    if request.method == "POST":
        answer = request.POST.get('answer')

        PollVote.objects.create(
            poll=poll,
            user=request.user,
            answer=True if answer == 'yes' else False
        )

        return redirect('voting_list')

    return render(request, 'poll_detail.html', {
        'poll': poll
    })