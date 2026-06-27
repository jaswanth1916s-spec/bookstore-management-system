from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import CustomUser


class CustomUserCreationForm(UserCreationForm):
    """Signup form for the email-based CustomUser model."""

    class Meta:
        model = CustomUser
        fields = (
            "first_name",
            "last_name",
            "email",
            "phone_number",
        )

    def save(self, commit: bool = True):
        user = super().save(commit=False)
        # Ensure newsletter checkbox does not break save; ignore if missing.
        newsletter = self.data.get("newsletter")
        if commit:
            user.save()
        # You could persist newsletter preference to profile here if needed.
        return user


