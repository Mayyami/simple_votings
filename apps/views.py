from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout, login as auth_login, authenticate
from .models import Poll, PollVote, User, Complaints


def logout_view(request):
    logout(request)
    return redirect('/')  # Перенаправляем на главную страницу после выхода


def login_view(request): # Обработка входа пользователя
    if request.method == 'POST': # Если форма отправлена
        username = request.POST.get('username') # Получаем имя пользователя из формы
        password = request.POST.get('password') # Получаем пароль из формы
        user = authenticate(request, username=username, password=password) # Аутентифицируем пользователя
        if user is not None: # Если аутентификация успешна
            auth_login(request, user) # Входим в систему
            return redirect('/') # Перенаправляем на главную страницу
        else: # Если аутентификация не удалась
            error = "Неверное имя пользователя или пароль"
    else:
        error = None
    return render(request, 'registration/login.html', {'error': error})


def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        if password1 == password2 and len(password1) >= 8:
            try:
                user = User.objects.create_user(login=username, password=password1) # Создаем нового пользователя 
                auth_login(request, user) # Входим в систему
                return redirect('/') # Перенаправляем на главную страницу
            except:
                error = "Пользователь уже существует"
        else:
            error = "Пароли не совпадают или слишком короткий"
    else:
        error = None
    return render(request, 'registration/register.html', {'error': error}) # Рендерим страницу регистрации с возможной ошибкой


@login_required
def voting_page(request, poll_id): # Просмотр страницы голосования
    poll = get_object_or_404(Poll, poll_id=poll_id) # Получаем опрос по его ID или возвращаем 404
 
    try: # Пытаемся получить голос пользователя для данного опроса
        user_vote = PollVote.objects.get(user=request.user, poll=poll) # Если голос найден, сохраняем его
    except PollVote.DoesNotExist: # Если голос не найден
        user_vote = None # Устанавливаем user_vote в None

    if request.method == "POST": # Если форма отправлена
        answer = request.POST.get("answer") # Получаем ответ из формы
        if answer in poll.get_choices_list() and not user_vote: # Проверяем, что ответ валиден и пользователь еще не голосовал
            PollVote.objects.create(user=request.user, poll=poll, answer=answer) # Создаем новый голос
            return redirect("vote-details", poll_id=poll_id) # Перенаправляем на страницу голосования
 
    question, choices_list = poll.get_question_and_choices() # Получаем вопрос и варианты ответов опроса
    votes_counts = {} # Словарь для хранения количества голосов за каждый вариант ответа
    for choice in choices_list: # Для каждого варианта ответа
        votes_counts[choice] = PollVote.objects.filter(poll=poll, answer=choice).count() # Считаем количество голосов за этот вариант

    participants_count = sum(votes_counts.values())  # Общее количество участников голосования

    context = { # Контекст для рендеринга шаблона
        "user_data": {
            "id": request.user.user_id,
            "username": request.user.login,
            "votes_participated": PollVote.objects.filter(user=request.user).count(),
            "complaints_submitted": request.user.complaints.count(),
        },
        "voting": {
            "title": question,
            "author_id": poll.created_by.user_id,
            "author_name": poll.created_by.login,
            "created_at": poll.created_at.date(),
            "participants_count": participants_count,
            "options": [
                {"id": i+1, "text": choice, "votes_count": votes_counts[choice]}
                for i, choice in enumerate(choices_list)
            ],
            "has_voted": bool(user_vote),
            "user_vote": user_vote.answer if user_vote else None,
        }
    }

    return render(request, "voting_page.html", context)


@login_required
def create_poll(request):
    if request.method == "POST":
        question = request.POST.get("question")
        choices = request.POST.getlist("choices")
        choices = [choice.strip() for choice in choices if choice.strip()]
        if question and len(choices) >= 2:
            choices_str = ";".join(choices)
            full_question = f"{question}?{choices_str}"
            Poll.objects.create(question=full_question, created_by=request.user)
            return redirect("/")

    return render(request, "create_poll.html")


@login_required
def complaint(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        if title and description:
            Complaints.objects.create(
                user=request.user,
                title=title,
                description=description
            )
            return redirect('complaint_list')
    return render(request, 'complaint.html')


def complaint_list(request):
    complaints = Complaints.objects.all()
    return render(request, 'complaint_list.html', {'complaints': complaints})


def main(request):
    polls = Poll.objects.all() #Получаем все голосования
    poll_votes_count = {} #Создаём словарь, который будет хранить в себе голосование и связанное с ним количество голосований
    for poll in polls:
        total_votes = PollVote.objects.filter(poll=poll).count() #Подсчитываем общее количество голосов для голосования
        poll_votes_count[poll] = total_votes #И добавляем это голосование вместе с общем количеством голосов
    if poll_votes_count: #Проверяем не пуст ли словарь с голосованиями
        max_poll = max(poll_votes_count, key=poll_votes_count.get) #Находим максимальное количество голосов и присваим переменной max_poll голосование связанное с этим количеством голосов
    else:
        max_poll = None #Если словарь пуст то max_poll ничему не равно
    max_poll_id = Poll.poll_id.filter(poll = max_poll) #Находим id для голосования с максимальным количеством голосов
    context = {
        'max_poll_id' : max_poll_id,
        'max_poll' : max_poll
        }
    return render(request, 'index.html', context)


@login_required
def profile(request):
    user = request.user
    created_polls = Poll.objects.filter(created_by = user).count() #Считаем количество голосований, которые создал юзер
    poll_votes = PollVote.objects.filter(User = user).count() #Считаем количесство голосований, в которых юзер принимал участие
    user_complaints = Complaints.objects.filter(User = user).count() #Считаем количество жалоб, которые юзер отправил
    context = {
        'user': user,
        'created_polls': created_polls,
        'poll_votes' : poll_votes,
        'user_complaints' : user_complaints
    }
    return render(request, 'profile.html', context)


@login_required
def voting_list(request):
    all_objects = Poll.objects.all()
    context = {
        'Polls': all_objects
    }
    return render(request, 'voting_list.html', context)
