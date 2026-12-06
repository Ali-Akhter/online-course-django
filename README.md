# Online Course – Django Mock Exam Feature

A Django application for online courses with lessons and a mock exam
(pass mark: 70%).

## Features
- Course and lesson models managed through the Django admin
- Question and Choice models for exam questions
- Submission model that stores each exam attempt
- Mock exam submission and result evaluation
- Bootstrap 5 templates

## Setup

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations onlinecourse
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_demo      # optional demo data
python manage.py runserver
```

- Course list: http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/
- Login: http://127.0.0.1:8000/accounts/login/