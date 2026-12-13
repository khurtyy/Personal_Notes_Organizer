# Personal Notes and Knowledge Organizer

A Django web application for creating, organizing, searching, and managing personal notes. It uses user accounts, categories, pinned notes, and data ownership rules so each registered user can manage only their own notes and categories.

## Main Features

- User registration, login, and logout
- Personal note creation, detail viewing, editing, and deletion
- Category creation, editing, deletion, and note assignment
- Search by note title or content
- Category filtering
- Pinned and unpinned notes
- Django pagination with 10 notes per page
- Data ownership: users can only view, edit, and delete their own notes and categories
- Django Admin for application data management
- Responsive Bootstrap 5 interface
- Django success and error messages

## Technologies Used

- Python
- Django 6.1.4
- SQLite
- HTML
- CSS
- JavaScript
- Bootstrap 5

## Project Folder Structure

```text
Personal_Notes_Organizer/
|-- accounts/
|   |-- migrations/
|   |-- forms.py
|   |-- tests.py
|   |-- urls.py
|   `-- views.py
|-- config/
|   |-- static/
|   |   `-- css/site.css
|   |-- templates/
|   |   |-- accounts/
|   |   |-- notes/
|   |   `-- base.html
|   |-- settings.py
|   |-- urls.py
|   `-- wsgi.py
|-- notes/
|   |-- management/
|   |   `-- commands/seed_sample_data.py
|   |-- migrations/
|   |-- admin.py
|   |-- forms.py
|   |-- models.py
|   |-- tests.py
|   |-- urls.py
|   `-- views.py
|-- db.sqlite3
|-- manage.py
|-- requirements.txt
`-- README.md
```

## Windows PowerShell Installation

Open Windows PowerShell and move to the project directory:

```powershell
cd C:\Users\Teacher\Desktop\Personal_Notes_Organizer
```

### 1. Create a Virtual Environment

```powershell
python -m venv venv
```

### 2. Activate the Virtual Environment

```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, allow scripts for the current PowerShell session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The project dependencies are listed in `requirements.txt`.

### 4. Apply Database Migrations

```powershell
python manage.py makemigrations
python manage.py migrate
```

The project uses SQLite through `db.sqlite3`.

### 5. Create a Django Superuser

```powershell
python manage.py createsuperuser
```

Follow the prompts to enter a username, optional email address, and password. The superuser can access Django Admin at:

```text
http://127.0.0.1:8000/admin/
```

### 6. Run the Development Server

```powershell
python manage.py runserver
```

Open the local application at:

- Notes dashboard: `http://127.0.0.1:8000/notes/`
- Login: `http://127.0.0.1:8000/accounts/login/`
- Registration: `http://127.0.0.1:8000/accounts/register/`
- Django Admin: `http://127.0.0.1:8000/admin/`

The default local development URL is `http://127.0.0.1:8000/`.

## Running Tests

Run the complete test suite:

```powershell
python manage.py test
```

Run only the notes application tests:

```powershell
python manage.py test notes
```

Run only the accounts application tests:

```powershell
python manage.py test accounts
```

## Test Accounts

The project database currently contains the following active accounts:

| Account | Role | Access |
|---|---|---|
| `admin` | Superuser and staff | Django Admin at `http://127.0.0.1:8000/admin/` and the application Notes dashboard |
| `dashboardcheck` | Regular user | Application Notes dashboard at `http://127.0.0.1:8000/notes/` |

The original passwords for these accounts are not documented in this project and are unknown from the database. Use the passwords originally assigned to each account when signing in. Passwords are not stored in plain text or included in this README.

## Sample Data

The `seed_sample_data` management command creates 12 realistic sample notes and useful categories for the existing `admin` superuser account.

Create the sample data:

```powershell
python manage.py seed_sample_data
```

The command is safe to run repeatedly:

- It does not delete or overwrite existing notes or categories.
- It does not create or modify user accounts.
- It does not assign sample data to other accounts.
- It reuses existing matching categories and avoids duplicate sample notes.

The command requires an existing superuser account named `admin`.

## Render Deployment

The project includes `render.yaml` and uses Gunicorn with WhiteNoise.

For Render, set `DJANGO_SECRET_KEY` to a securely generated value. The deployment configuration enables HTTPS redirects and secure cookies.
The Render configuration creates a PostgreSQL database and provides its connection string to Django through `DATABASE_URL`. Without `DATABASE_URL`, local development continues to use SQLite at `db.sqlite3`.

The Render build command installs dependencies, collects static files, and applies migrations:

```powershell
python -m pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate
```

The production process command is:

```powershell
gunicorn config.wsgi:application
```
