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
from .models import Poll, PollVote, User

@login_required
def voting_page(request, poll_id):

    poll = get_object_or_404(Poll, poll_id=poll_id)

    try:
        user_vote = PollVote.objects.get(user=request.user, poll=poll)
    except PollVote.DoesNotExist:
        user_vote = None

    if request.method == "POST":
        answer = request.POST.get("answer")
        if answer in ("Да", "Нет") and not user_vote:
            PollVote.objects.create(user=request.user, poll=poll, answer=answer)
            return redirect("voting_page", poll_id=poll_id)

    yes_votes = PollVote.objects.filter(poll=poll, answer="Да").count()
    no_votes = PollVote.objects.filter(poll=poll, answer="Нет").count()

    context = {
        "user_data": {
            "id": request.user.user_id,
            "username": request.user.login,
            "votes_participated": PollVote.objects.filter(user=request.user).count(),
            "complaints_submitted": request.user.complaints.count(),
        },
        "voting": {
            "title": poll.question,
            "author_id": poll.created_by.user_id,
            "author_name": poll.created_by.login,
            "created_at": poll.created_at.date(),
            "participants_count": yes_votes + no_votes,
            "options": [
                {"id": 1, "text": "Да", "votes_count": yes_votes},
                {"id": 2, "text": "Нет", "votes_count": no_votes},
            ],
            "has_voted": bool(user_vote),
            "user_vote": user_vote.answer if user_vote else None,
        }
    }

    return render(request, "voting_page.html", context)