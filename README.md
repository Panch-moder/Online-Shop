# Online Shop website (frontend + backend)

**Note:** Work in progress (WIP).

I made this site for personal use and for business goals. I was chasing minimal size, zero JavaScript use (except HTMX). And it's already deployed on Amvera hosting. 

## Requirements

- Python (3.12+)
- Django 6.1.1
- pillow 12.3.0
- python3-venv

## Installation

1. Clone the repository.

   ```bash
   git clone https://github.com/Panch-moder/Online-Shop.git
   cd Online-Shop
   ```

2. Create and activate virtual environment.

   **Linux / macOS:**
   
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
   **Windows:**
   
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```
   
4. Install dependencies.

   ```bash
   pip install -r requirements.txt
   ```

5. Configure the virtual environment. Create `.env` text file near the `manage.py` file.

   **Linux / macOS:**

   ```bash
   touch .env
   python3 -c "import secrets; print('DJANGO_SECRET_KEY=' + secrets.token_urlsafe(50))" >> .env
   ```
   **Windows:**

   ```bash
   type nul > .env
   python -c "import secrets; print('DJANGO_SECRET_KEY=' + secrets.token_urlsafe(50))" >> .env
   ```

6. Migrate and create admin.

   **Linux / macOS:**

   ```bash
   python3 manage.py migrate
   python3 manage.py createsuperuser
   ```

   **Windows:**

   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

7. Start the website.

   **Linux / macOS:**

   
   ```bash
   python3 manage.py runserver
   ```

   **Windows:**

   
   ```bash
   python manage.py runserver 
   ```

## Usage

- `http://127.0.0.1:8000/` - Opens the main page of the site. 
- `http://127.0.0.1:8000/admin/` - Opens an admin page. Where you could add products, images for them. See orders, registered users.

## License

[MIT](LICENSE) © [Panch-moder](https://github.com/Panch-moder).
