from django.contrib import admin
from .models import Book, Profile, BorrowRequest

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "isbn", "owner", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("title", "author", "isbn", "owner__username")
    readonly_fields = ("created_at", "updated_at")

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "display_name")

@admin.register(BorrowRequest)
class BorrowRequestAdmin(admin.ModelAdmin):
    list_display = ("book", "requester", "request_type", "status", "created_at")
    list_filter = ("status", "request_type")
    search_fields = ("book__title", "requester__username")
