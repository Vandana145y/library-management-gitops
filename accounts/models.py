
from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):

    librarian = models.BooleanField(default=False)

    registered_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.username
