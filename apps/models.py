from django.db import models


class User(models.Model):
    login = models.CharField(max_length=50, unique=True) # Уникальный логин пользователя
    password = models.CharField(max_length=128) # Хранение пароля
    user_id = models.AutoField(primary_key=True) # Уникальный идентификатор пользователя

    def __str__(self):
        return self.login


