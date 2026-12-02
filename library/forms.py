import os
from django import forms
from django.conf import settings
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from .models import Book, Profile, BorrowRequest, valid_isbn


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=40, required=True)

    class Meta:
        model = User
        fields = ("username", "first_name", "email", "password1", "password2")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError("An account with this email already exists.")
        return email


class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ["title", "author", "isbn", "edition", "copy_count", "status", "description"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4, "maxlength": 1200}),
            "edition": forms.NumberInput(attrs={"min": 1, "max": 30}),
            "copy_count": forms.NumberInput(attrs={"min": 1, "max": 20}),
        }

    def clean_title(self):
        value = self.cleaned_data["title"].strip()
        if not value:
            raise ValidationError("Book title is required.")
        return value

    def clean_author(self):
        value = self.cleaned_data["author"].strip()
        if not value:
            raise ValidationError("Author name is required.")
        return value

    def clean_isbn(self):
        value = self.cleaned_data["isbn"].strip()
        if not valid_isbn(value):
            raise ValidationError("Enter a valid ISBN-10 or ISBN-13 (hyphens/spaces are allowed).")
        return value


class BorrowRequestForm(forms.ModelForm):
    class Meta:
        model = BorrowRequest
        fields = ["request_type", "message"]
        widgets = {"message": forms.Textarea(attrs={"rows": 3, "maxlength": 500,
                                                     "placeholder": "Tell the owner when you need the book..."})}

    def clean_message(self):
        value = self.cleaned_data["message"].strip()
        if len(value) < 10:
            raise ValidationError("Please enter at least 10 characters.")
        return value


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["display_name", "avatar"]

    def clean_avatar(self):
        avatar = self.cleaned_data.get("avatar")
        if not avatar:
            return avatar
        ext = os.path.splitext(avatar.name)[1].lower()
        allowed = getattr(settings, "AVATAR_ALLOWED_EXTENSIONS", [".jpg", ".jpeg", ".png", ".webp"])
        if ext not in allowed:
            raise ValidationError("Allowed image formats: JPG, JPEG, PNG and WEBP.")
        max_size = getattr(settings, "MAX_AVATAR_SIZE", 2 * 1024 * 1024)
        if avatar.size > max_size:
            raise ValidationError("Avatar must be 2 MB or smaller.")
        return avatar
