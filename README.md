# ShelfShare — Community Library & Book Exchange Hub

A Django full-stack practical project for a postgraduate student housing community. It includes a public showcase, searchable/paginated catalog, authenticated book CRUD, borrow/swap/inquiry requests, member portal, profile avatars, and Django administration.

## 1. Included features mapped to the rubric

1. **HTML, CSS & validation:** responsive templates and CSS; required title/author; ISBN-10/ISBN-13 checksum validation; edition 1–30; copy count 1–20; controlled availability choices; request message validation.
2. **Django/templates:** `book_exchange` project and `library` app; shared `base.html`; dynamic availability badges; navigation and context data.
3. **CRUD:** add, detail, edit and delete books using Django ORM. Only the listing owner (or staff) can edit/delete. Login required for changes.
4. **Authentication/profile:** signup, login, logout; profile portal; avatar JPG/JPEG/PNG/WEBP validation and 2 MB maximum. Django admin is at `/admin/`.
5. **Pagination:** six books per page; Previous/Next; invalid page text and out-of-range pages handled safely.
6. **Git/hosting:** Git workflow and PythonAnywhere deployment instructions below.

## 2. Run locally (Windows PowerShell)

Open PowerShell in the folder containing `manage.py`:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py makemigrations library
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/` for the public site and `http://127.0.0.1:8000/admin/` for Django administration.

If PowerShell blocks activation, run this once in the current terminal:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

## 3. Main URLs

- `/` — public showcase
- `/books/` — searchable, filterable, paginated catalog
- `/books/add/` — create a listing (login required)
- `/books/<id>/` — book detail
- `/books/<id>/edit/` and `/books/<id>/delete/` — owner-protected CRUD
- `/books/<id>/request/` — borrow/swap/inquiry form
- `/signup/`, `/accounts/login/`, `/accounts/logout/` — authentication
- `/dashboard/` — member portal
- `/profile/` — avatar/profile management
- `/my-requests/` — sent and received requests
- `/admin/` — Django administration

## 4. Suggested Git workflow (GitHub)

Create an empty GitHub repository named `community-library-exchange` (do not add a README if you already have this one). In the project folder:

```bash
git init
git add .
git commit -m "Initial Django project and library app"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/community-library-exchange.git
git push -u origin main
```

Use incremental commits as you implement/test each rubric item, for example:
```bash
git add .
git commit -m "Add book model and validated listing forms"
git add .
git commit -m "Implement owner-protected book CRUD"
git add .
git commit -m "Add authentication and profile avatar upload"
git add .
git commit -m "Add catalog pagination and search"
git add .
git commit -m "Prepare production settings and deployment guide"
git push
```
Replace `YOUR-USERNAME` with your GitHub username. Never commit real passwords, secret keys, or a production database/media files.

## 5. PythonAnywhere deployment

### A. Upload the project
1. Push the project to GitHub.
2. In PythonAnywhere, open **Consoles → Bash**.
3. Clone your repository:
   ```bash
   git clone https://github.com/YOUR-USERNAME/community-library-exchange.git
   cd community-library-exchange
   ```
   Or upload/extract the ZIP into your home directory.

### B. Create virtual environment and install
```bash
python3.13 -m venv ~/.virtualenvs/shelfshare-venv
source ~/.virtualenvs/shelfshare-venv/bin/activate
pip install -r requirements.txt
```
If your PythonAnywhere account does not offer Python 3.13, choose an available Python 3.12 or 3.13 version in the Web tab and create the venv with that same version.

### C. Production settings
Set environment variables in your WSGI file before importing Django (replace `YOURUSERNAME`):
```python
import os, sys
project_home = "/home/YOURUSERNAME/community-library-exchange"
if project_home not in sys.path:
    sys.path.insert(0, project_home)

os.environ["DJANGO_SETTINGS_MODULE"] = "book_exchange.settings"
os.environ["DJANGO_DEBUG"] = "False"
os.environ["DJANGO_ALLOWED_HOSTS"] = "YOURUSERNAME.pythonanywhere.com"
os.environ["DJANGO_SECRET_KEY"] = "paste-a-long-random-secret-here"

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```
Use a unique secret key; do not publish it in GitHub. In the PythonAnywhere **Web** tab, set the virtualenv path to:
`/home/YOURUSERNAME/.virtualenvs/shelfshare-venv`

### D. Database and static/media files
In Bash, from the project folder:
```bash
python manage.py makemigrations library
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py createsuperuser
```
In the PythonAnywhere **Web** tab, add static file mappings:
- URL `/static/` → `/home/YOURUSERNAME/community-library-exchange/staticfiles`
- URL `/media/` → `/home/YOURUSERNAME/community-library-exchange/media`

The SQLite database (`db.sqlite3`) and uploaded avatars (`media/`) remain on your PythonAnywhere account filesystem. Back them up; do not delete them when updating code. For a production-grade multi-user deployment, use a managed persistent database and object storage for uploads.

### E. Reload and test
Click **Reload** on the Web tab. Test the live homepage, signup/login, create/edit/delete listing, avatar upload, pagination and `/admin/`. Confirm `DEBUG=False` and the host is included in `DJANGO_ALLOWED_HOSTS`.

## 6. Important demo checklist

- Create a superuser and show `/admin/` separately from the public website.
- Create two ordinary accounts so one user can list a book and the other can send a request.
- Use valid ISBN examples such as `9780132350884` or `0306406152`.
- Add at least seven books to demonstrate multiple catalog pages.
- Try invalid ISBN, blank title, edition 0/31, copies 0/21 and an avatar larger than 2 MB to demonstrate validation.
- Log in as a different user and verify edit/delete controls are blocked for another member's listing.
- In your GitHub repository, show the sequence of meaningful commits and the final PythonAnywhere live URL.

**Note:** This is an educational starter implementation. Review and test it in your environment before your practical evaluation. The app uses SQLite by default; keep the database and `media/` directory persistent on the host.
