from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .forms import SignUpForm, BookForm, BorrowRequestForm, ProfileForm
from .models import Book, BorrowRequest, Profile


def home(request):
    featured_books = Book.objects.filter(status__in=[Book.STATUS_AVAILABLE, Book.STATUS_SWAP])[:3]
    return render(request, "library/home.html", {"featured_books": featured_books})


def catalog(request):
    books = Book.objects.select_related("owner").all()
    query = request.GET.get("q", "").strip()
    if query:
        books = books.filter(Q(title__icontains=query) | Q(author__icontains=query) | Q(isbn__icontains=query))
    status = request.GET.get("status", "").strip()
    if status in dict(Book.STATUS_CHOICES):
        books = books.filter(status=status)
    paginator = Paginator(books, 6)
    page_number = request.GET.get("page")
    try:
        page_obj = paginator.page(page_number)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages or 1)
    return render(request, "library/catalog.html", {
        "page_obj": page_obj, "query": query, "selected_status": status,
    })


def book_detail(request, pk):
    book = get_object_or_404(Book.objects.select_related("owner"), pk=pk)
    return render(request, "library/book_detail.html", {"book": book})


@login_required
def book_create(request):
    if request.method == "POST":
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save(commit=False)
            book.owner = request.user
            book.save()
            messages.success(request, "Your book listing has been published.")
            return redirect("book_detail", pk=book.pk)
    else:
        form = BookForm()
    return render(request, "library/book_form.html", {"form": form, "page_title": "Add a book"})


@login_required
def book_update(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if book.owner_id != request.user.id and not request.user.is_staff:
        messages.error(request, "You can edit only your own listings.")
        return redirect("book_detail", pk=book.pk)
    if request.method == "POST":
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, "Listing updated successfully.")
            return redirect("book_detail", pk=book.pk)
    else:
        form = BookForm(instance=book)
    return render(request, "library/book_form.html", {"form": form, "page_title": "Edit listing"})


@login_required
def book_delete(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if book.owner_id != request.user.id and not request.user.is_staff:
        messages.error(request, "You can delete only your own listings.")
        return redirect("book_detail", pk=book.pk)
    if request.method == "POST":
        book.delete()
        messages.success(request, "Book listing deleted.")
        return redirect("dashboard")
    return render(request, "library/book_confirm_delete.html", {"book": book})


@login_required
def book_request(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if book.owner_id == request.user.id:
        messages.error(request, "You cannot request your own book.")
        return redirect("book_detail", pk=pk)
    if request.method == "POST":
        form = BorrowRequestForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.book = book
            item.requester = request.user
            item.save()
            messages.success(request, "Your request has been sent to the book owner.")
            return redirect("my_requests")
    else:
        form = BorrowRequestForm()
    return render(request, "library/request_form.html", {"form": form, "book": book})


def signup(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Welcome! Your account has been created.")
            return redirect("dashboard")
    else:
        form = SignUpForm()
    return render(request, "registration/signup.html", {"form": form})


@login_required
def dashboard(request):
    my_books = Book.objects.filter(owner=request.user)
    incoming = BorrowRequest.objects.filter(book__owner=request.user).select_related("book", "requester")
    return render(request, "library/dashboard.html", {
        "my_books": my_books, "incoming_requests": incoming[:8],
        "book_count": my_books.count(),
        "pending_count": incoming.filter(status=BorrowRequest.STATUS_PENDING).count(),
    })


@login_required
def profile_edit(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated.")
            return redirect("profile_edit")
    else:
        form = ProfileForm(instance=profile)
    return render(request, "library/profile_edit.html", {"form": form, "profile": profile})


@login_required
def my_requests(request):
    sent = BorrowRequest.objects.filter(requester=request.user).select_related("book", "book__owner")
    received = BorrowRequest.objects.filter(book__owner=request.user).select_related("book", "requester")
    return render(request, "library/my_requests.html", {"sent_requests": sent, "received_requests": received})


@login_required
@require_POST
def request_status_update(request, pk):
    item = get_object_or_404(BorrowRequest, pk=pk, book__owner=request.user)
    action = request.POST.get("action")
    if action in [BorrowRequest.STATUS_APPROVED, BorrowRequest.STATUS_DECLINED]:
        item.status = action
        item.save(update_fields=["status"])
        messages.success(request, "Request status updated.")
    return redirect("my_requests")
