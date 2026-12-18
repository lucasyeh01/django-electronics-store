# Electronics Storefront

## Project Overview

A Django prototype for a branded electronics catalogue. The original database, product photos and branding assets are excluded.

## Features

- Browse by category and change cart quantities.
- Convert carts into orders and inspect order history.
- Review orders and update products from an administrator interface.

## Tech Stack

Python, Django, Pillow, SQLite, HTML, CSS and JavaScript.

## Project Structure

apple/ configures Django. store/ defines models, views, routes and migrations. templates/ and static/ contain the presentation layer.

## Installation and Usage

Set DJANGO_SECRET_KEY to a new random value in an isolated environment.

    python -m pip install -r requirements.txt
    python manage.py check
    python manage.py migrate
    python manage.py runserver 127.0.0.1:8000

Use dummy records only. The review version hashes new passwords and checks hashes at login. It requires a fresh database. The custom account and permission flows still require a security review. Debug mode is disabled, so static assets need separate serving.

## Methodology and Architecture

The views connect user and admin records to products, cart items, orders and order lines through Django ORM queries. Checkout records an order.

## Results

The original header identifies Django 3.2.25. The requirements specify a newer compatibility target for local checks.

Django 5.2 system checks passed. Registration, checkout and production security were not tested.

Django 5.2 checks, in-memory migrations, registration, hash verification and sign-in passed. Checkout and production security were not tested.
