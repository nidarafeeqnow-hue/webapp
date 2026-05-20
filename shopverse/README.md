# ShopVerse

ShopVerse is a full-stack Django e-commerce platform with accounts, catalog browsing, wishlist, cart, coupons, checkout, mock payments, order history, reviews, a staff dashboard, JWT-ready API endpoints, dark mode, and responsive HTML/CSS/JavaScript.

## Folder Structure

```text
shopverse/
  accounts/        registration, login, profiles
  products/        catalog, categories, reviews, wishlist, newsletter, API
  cart/            cart items and coupons
  orders/          checkout, orders, stock deduction
  payments/        demo payment flow
  config/          Django settings and root URLs
  templates/       reusable Django templates
  static/          CSS, JavaScript, placeholder assets
  media/           uploaded product/profile images
```

## Local Setup

```bash
cd shopverse
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_shop
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

## Key URLs

- Storefront: `/`
- Catalog: `/shop/`
- Cart: `/cart/`
- Checkout: `/orders/checkout/`
- Account dashboard: `/accounts/dashboard/`
- Staff dashboard: `/dashboard/admin/`
- Django admin: `/admin/`
- Products API: `/api/products/`
- JWT login: `/api/token/`

## PostgreSQL Later

Set these in `.env`:

```env
DB_ENGINE=django.db.backends.postgresql
DB_NAME=shopverse
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
```

Then run migrations again.

## Docker

```bash
cd shopverse
copy .env.example .env
docker compose up --build
```

## Payment Integration Notes

The current payment flow is intentionally a mock gateway. For Stripe or Razorpay, replace `payments.views.mock_payment` and `complete_payment` with SDK checkout session/order creation, store provider references on `Order.payment_reference`, and verify payment completion through webhooks before marking orders as paid.

## Deployment

### Render

1. Push this project to GitHub.
2. Create a Render Web Service.
3. Build command: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
4. Start command: `gunicorn config.wsgi:application`
5. Add environment variables from `.env.example`, set `DEBUG=False`, and configure `ALLOWED_HOSTS`.

### AWS or VPS

Use PostgreSQL, serve static files with WhiteNoise or a CDN, put Gunicorn behind Nginx, set secure cookies, and configure HTTPS.

### Vercel

Django is usually better suited to Render, Railway, Fly.io, or AWS. If using Vercel, deploy the frontend separately and expose Django as an API service elsewhere.

## Production Checklist

- Set a strong `SECRET_KEY`.
- Set `DEBUG=False`.
- Configure `ALLOWED_HOSTS`.
- Use PostgreSQL.
- Enable `CSRF_COOKIE_SECURE`, `SESSION_COOKIE_SECURE`, and HTTPS.
- Replace demo payments with provider SDK plus webhooks.
- Store media in S3 or another object store.
- Add automated tests for checkout and payment webhooks.
