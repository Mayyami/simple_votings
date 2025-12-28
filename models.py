from django.db import models


class User(models.Model):
    login = models.CharField(max_length=50, unique=True)
    password = models.CharField(max_length=128)
    user_id = models.AutoField(primary_key=True)

    def __str__(self):
        return self.login


class Poll(models.Model):
    question = models.CharField(max_length=200)
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='created_polls'
    )
    poll_id = models.AutoField(primary_key=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.question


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
