from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("books/", views.catalog, name="catalog"),
    path("books/<int:pk>/", views.book_detail, name="book_detail"),
    path("books/add/", views.book_create, name="book_create"),
    path("books/<int:pk>/edit/", views.book_update, name="book_update"),
    path("books/<int:pk>/delete/", views.book_delete, name="book_delete"),
    path("books/<int:pk>/request/", views.book_request, name="book_request"),
    path("signup/", views.signup, name="signup"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("profile/", views.profile_edit, name="profile_edit"),
    path("my-requests/", views.my_requests, name="my_requests"),
    path("requests/<int:pk>/status/", views.request_status_update, name="request_status_update"),
]
