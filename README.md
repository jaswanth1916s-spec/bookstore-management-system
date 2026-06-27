# Online Book Store (Django)

A simple full‑stack e-commerce app for a book store built with Django:

- User authentication (custom user model using **email** as login)
- Admin product/catalog management (categories + books)
- Session-based shopping cart
- Checkout creates **orders** + **order items**
- “My Orders” page for logged-in users

## Quick start (Windows / PowerShell)

From this folder:

1) Create/activate a virtual environment (a `venv/` is already present in this project; use it if it works for you)

```powershell
.\venv\Scripts\Activate.ps1
```

If activation is blocked, you can still run commands with:

```powershell
.\venv\Scripts\python.exe --version
```

2) Install dependencies

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

3) Run migrations

```powershell
.\venv\Scripts\python.exe manage.py migrate
```

4) (Optional) Create an admin user

```powershell
.\venv\Scripts\python.exe manage.py createsuperuser
```

5) (Optional) Populate books from CSV

```powershell
.\venv\Scripts\python.exe manage.py populate_from_csv
```

Uses `data/famous_books_authors_dataset.csv` (copy from Downloads if needed).
Removes placeholder books and adds real book names and authors from the CSV.

6) (Optional) Randomize book prices (so they aren’t all the same)

```powershell
.\venv\Scripts\python.exe manage.py randomize_book_prices
```

7) Start the dev server

```powershell
.\venv\Scripts\python.exe manage.py runserver
```

Open in Chrome:

- **Store**: http://127.0.0.1:8000/
- **Admin**: http://127.0.0.1:8000/admin/

## View database in DB Browser for SQLite

1. Install [DB Browser for SQLite](https://sqlitebrowser.org/).
2. Open `db.sqlite3` (in the project root) in DB Browser.
3. Browse tables: `accounts_customuser`, `books_book`, `books_category`, `orders_order`, `orders_orderitem`, etc.

## Features

- **Voice Assistant** (mic button): Say "search for [book]", "view cart", "my orders", "help".
- **Chatbot** (chat button): Type questions about books, cart, orders; get instant help.

## Environment variables

This project uses a `.env` file (already included) for local development.

- **For production**, you should generate a new `SECRET_KEY` and set `DEBUG=False`.

## Project structure

- `accounts/`: custom user model + registration
- `books/`: categories + books (catalog)
- `cart/`: session cart
- `orders/`: checkout + orders
- `templates/`, `static/`: UI templates and assets

