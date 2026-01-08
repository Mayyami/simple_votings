from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager


class UserManager(BaseUserManager):
    def create_user(self, login, password=None, **extra_fields):
        if not login:
            raise ValueError('The Login field must be set')
        user = self.model(login=login, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, login, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(login, password, **extra_fields)


class User(AbstractBaseUser):
    login = models.CharField(max_length=50, unique=True)
    password = models.CharField(max_length=128)
    user_id = models.AutoField(primary_key=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)

    objects = UserManager()

    USERNAME_FIELD = 'login'
    REQUIRED_FIELDS = []

    def __str__(self):
        return self.login

    def has_perm(self, perm, obj=None):
        return self.is_superuser

    def has_module_perms(self, app_label):
        return self.is_superuser


class Poll(models.Model):
    question = models.CharField(max_length=200)
    choices = models.TextField(default='', blank=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='created_polls'
    )
    poll_id = models.AutoField(primary_key=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.question

    def get_question_and_choices(self):
        if '?' in self.question:
            parts = self.question.split('?', 1)
            return parts[0].strip(), [choice.strip() for choice in parts[1].split(';') if choice.strip()]
        else:
            # For old polls, default to Да/Нет
            return self.question, ["Да", "Нет"]

    def get_choices_list(self):
        _, choices = self.get_question_and_choices()
        return choices


class PollVote(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='votes'
    )
    poll = models.ForeignKey(
        Poll,
        on_delete=models.CASCADE,
        related_name='votes'
    )
    answer = models.CharField(max_length=100)
    voted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'poll')

    def __str__(self):
        return f"{self.user.login} -> {self.poll.question[:30]}: {self.answer}"


class Complaints(models.Model):
    COMPLAINT_TARGET_CHOICES = (
        ('poll', 'Опрос'),
        ('vote', 'Голос'),
        ('other', 'Другое'),
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='complaints',
        verbose_name='Пользователь'
    )
    poll = models.ForeignKey(
        Poll,
        on_delete=models.CASCADE,
        related_name='complaints',
        null=True,
        blank=True,
        verbose_name='Опрос'
    )
    vote = models.ForeignKey(
        PollVote,
        on_delete=models.CASCADE,
        related_name='complaints',
        null=True,
        blank=True,
        verbose_name='Голос'
    )

    title = models.CharField(
        max_length=200,
        verbose_name='Заголовок жалобы'
    )
    description = models.TextField(
        verbose_name='Текст жалобы'
    )

    is_resolved = models.BooleanField(
        default=False,
        verbose_name='Решена'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )

    class Meta:
        verbose_name = 'Жалоба'
        verbose_name_plural = 'Жалобы'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.user.login})"
