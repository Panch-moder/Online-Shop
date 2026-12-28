# Online Shop website (frontend + backend)

**Note:** Work in progress (WIP).

I made this site for personal use, and for business goals. I was chasing minimal size, minimal Java Script use. And it's already deployed on Amvera hosting. 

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

   ```bash
   python3 -m venv venv
   
   source venv/bin/activate  # for Linux/macOS
   
   venv\Scripts\activate   # for Windows
   ```
   
3. Install dependencies.

   ```bash
   pip install -r requirements.txt
   ```

4. Adjust the virtual environment. Create .env text file near the "manage.py" file.

   ```bash
   touch .env # for Linux/ macOS
   python3 -c "import secrets; print('DJANGO_SECRET_KEY=' + secrets.token_urlsafe(50))" >> .env
   
   type nul > .env # for Windows
   python -c "import secrets; print('DJANGO_SECRET_KEY=' + secrets.token_urlsafe(50))" >> .env
   ```

5. Migrate and create admin.

   ```bash
   python3 manage.py migrate # for Linux/ macOS
   python3 manage.py createsuperuser
   
   python manage.py migrate # for Windows
   python manage.py createsuperuser
   ```

6. Start the website.

   ```bash
   python3 manage.py runserver # for Linux/ macOS
   
   python manage.py runserver # for Windows
   ```

## Usage

- `http://127.0.0.1:8000/` - Opens the main page of site. 
- `http://127.0.0.1:8000/admin/` - Opens an admin page. Where you could add products, images for them. See orders, registered users.

## License

[MIT](LICENSE) © [Panch-moder](https://github.com/Panch-moder).
