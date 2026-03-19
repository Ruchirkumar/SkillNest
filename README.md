# SkillNest
SkillNest is a Django-based freelancing platform where users can post projects, apply for jobs, and collaborate efficiently. It features user authentication, project management, and a scalable backend, inspired by platforms like Fiverr and Upwork.


# SkillNest - Freelancing Marketplace (Django)

SkillNest is a Fiverr + Upwork style freelancing platform built with Django.
It supports:
- Client and Freelancer roles
- Service marketplace
- Project posting and proposal workflow
- Proposal acceptance/rejection
- Contract creation and chat messaging
- Modern responsive UI with modular CSS

## Tech Stack

- Python 3.11+
- Django 5.x
- SQLite (default)
- Bootstrap + custom CSS

## Apps

- `users`: custom user model, roles, freelancer profile, notifications
- `accounts`: login/signup/auth views and forms
- `gigs`: service marketplace
- `projects`: project posting + proposals
- `orders`: contracts + chat messaging
- `reviews`: service reviews

## User Roles

- **Client**
  - Post projects
  - View proposals
  - Accept/reject proposals
  - Chat with assigned freelancer
- **Freelancer**
  - Create/manage services
  - Browse projects
  - Submit proposals
  - Chat with clients

## Main Workflows

1. Client posts project -> Freelancer submits proposal
2. Client accepts proposal -> Contract is auto-created
3. Client and Freelancer chat in contract detail page
4. Client can also start chat directly from a service page

## Project Setup

Run from project root (where `manage.py` exists):

```bash
python -m venv .venv
.venv\Scripts\activate
pip install django pillow
python manage.py migrate
python manage.py runserver
```

Open: `http://127.0.0.1:8000/`

## Useful Commands

```bash
python manage.py check
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

## URL Overview

- `/` -> Service marketplace home
- `/accounts/signup/` -> Signup
- `/accounts/login/` -> Login
- `/users/dashboard/` -> Role-based dashboard
- `/projects/` -> Projects list
- `/orders/` -> Contracts list
- `/admin/` -> Django admin

## Static and Media

- Static files: `static/`
- Media uploads: `media/`
- In development, media is served via `settings.DEBUG`.

## Notes

- `AUTH_USER_MODEL` is `users.User`.
- Default DB is SQLite (`db.sqlite3`).
- UI styles are modularized into:
  - `static/css/app.css`
  - `static/css/layout.css`
  - `static/css/auth.css`
  - `static/css/dashboard.css`
  - `static/css/marketplace.css`
  - `static/css/contracts.css`

## Current Status

This is an active development MVP with end-to-end core flows working:
- auth
- project/proposal
- proposal decision
- contract chat
- service-to-freelancer chat entry

