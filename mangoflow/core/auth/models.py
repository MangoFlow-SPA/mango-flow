"""MangoFlow User model — email as primary identifier.

When auth.enabled=True in app.config.py, this model replaces Django's
default User. The developer can extend it in their models/ directory.
"""

from __future__ import annotations

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


class MangoUserManager(BaseUserManager):
    """Custom manager that uses email as the unique identifier."""

    def create_user(self, email: str, password: str | None = None, **extra_fields):
        if not email:
            raise ValueError("Email is required.")
        email = self.normalize_email(email)
        extra_fields.setdefault("username", email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email: str, password: str | None = None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self.create_user(email, password, **extra_fields)


class MangoUser(AbstractUser):
    """Extended User model with email as the primary login field.

    Fields inherited from AbstractUser: username, first_name, last_name,
    email, is_staff, is_active, date_joined, password, last_login.

    Added fields: avatar, bio, role.
    """

    email = models.EmailField(unique=True)
    avatar = models.ImageField(upload_to="avatars/", blank=True)
    bio = models.TextField(blank=True)
    role = models.CharField(max_length=50, blank=True, default="user")

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []  # email is already required as USERNAME_FIELD

    objects = MangoUserManager()

    class Meta:
        # Only create this table if auth is enabled and no custom user model
        # For now, make it abstract — the user extends it in their project
        abstract = True
        verbose_name = "user"
        verbose_name_plural = "users"

    def __str__(self):
        return self.email
