import re
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.utils import timezone


def valid_isbn(value):
    """Accept ISBN-10 or ISBN-13, optionally containing spaces/hyphens."""
    raw = re.sub(r"[\s-]", "", value or "").upper()
    if len(raw) == 10:
        if not re.fullmatch(r"\d{9}[\dX]", raw):
            return False
        total = sum((10 - i) * (10 if ch == "X" else int(ch)) for i, ch in enumerate(raw))
        return total % 11 == 0
    if len(raw) == 13 and raw.isdigit():
        total = sum(int(ch) * (1 if i % 2 == 0 else 3) for i, ch in enumerate(raw[:12]))
        check = (10 - total % 10) % 10
        return check == int(raw[-1])
    return False


class Book(models.Model):
    STATUS_AVAILABLE = "available"
    STATUS_RESERVED = "reserved"
    STATUS_BORROWED = "borrowed"
    STATUS_SWAP = "swap"
    STATUS_CHOICES = [
        (STATUS_AVAILABLE, "Available"),
        (STATUS_RESERVED, "Reserved"),
        (STATUS_BORROWED, "Borrowed"),
        (STATUS_SWAP, "Available for swap"),
    ]

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="books")
    title = models.CharField(max_length=180)
    author = models.CharField(max_length=120)
    isbn = models.CharField(max_length=20, unique=True)
    edition = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(30)])
    copy_count = models.PositiveSmallIntegerField(default=1, validators=[MinValueValidator(1), MaxValueValidator(20)])
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default=STATUS_AVAILABLE)
    description = models.TextField(blank=True, max_length=1200)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def clean(self):
        super().clean()
        if self.isbn and not valid_isbn(self.isbn):
            raise ValidationError({"isbn": "Enter a valid ISBN-10 or ISBN-13 number."})
        if self.title and not self.title.strip():
            raise ValidationError({"title": "Title cannot be blank."})
        if self.author and not self.author.strip():
            raise ValidationError({"author": "Author cannot be blank."})

    def save(self, *args, **kwargs):
        self.isbn = re.sub(r"[\s-]", "", self.isbn or "").upper()
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} — {self.author}"


class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    display_name = models.CharField(max_length=80, blank=True)

    def __str__(self):
        return f"{self.user.username}'s profile"


class BorrowRequest(models.Model):
    REQUEST_BORROW = "borrow"
    REQUEST_SWAP = "swap"
    REQUEST_INFO = "inquiry"
    REQUEST_CHOICES = [
        (REQUEST_BORROW, "Borrow"),
        (REQUEST_SWAP, "Swap"),
        (REQUEST_INFO, "Ask a question"),
    ]
    STATUS_PENDING = "pending"
    STATUS_APPROVED = "approved"
    STATUS_DECLINED = "declined"
    REQUEST_STATUS = [
        (STATUS_PENDING, "Pending"),
        (STATUS_APPROVED, "Approved"),
        (STATUS_DECLINED, "Declined"),
    ]

    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="requests")
    requester = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="book_requests")
    request_type = models.CharField(max_length=10, choices=REQUEST_CHOICES, default=REQUEST_BORROW)
    message = models.CharField(max_length=500)
    status = models.CharField(max_length=10, choices=REQUEST_STATUS, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_request_type_display()} for {self.book.title} by {self.requester}"
