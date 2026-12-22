# VELORA — Full-Stack E-Commerce Website

VELORA is a bilingual fashion e-commerce web application built with Python, Django, SQLite, HTML, CSS and JavaScript. It demonstrates a full-stack shopping experience, from product discovery and customer accounts to checkout and order management. The source code can be downloaded and run locally for educational demonstrations, portfolio review and further development.

![VELORA winter storefront](docs/home.jpg)

## Key features

- Responsive fashion storefront with eight preloaded sample products and four collections.
- English and Simplified Chinese interface with independently configured USD and CNY prices.
- Search, collection and department filters, sorting, product details and rule-based recommendations.
- Customer registration, login, logout and persistent wishlists.
- Session-based shopping cart with size and quantity selection.
- Simulated checkout with approval and decline outcomes, customer order history and delivery tracking.
- Django administration for catalog and order management.
- Automated tests and a manual verification guide.

## Technology stack

| Layer | Technology |
| --- | --- |
| Frontend | HTML, CSS, JavaScript, Django templates |
| Backend | Python, Django |
| Database | SQLite and Django ORM |
| Authentication | Django authentication and session middleware |
| Testing | Django test framework (16 test cases supplied) |

## Run locally on Windows

Clone this repository, or download and extract it as a ZIP, then open the folder containing `manage.py` in VS Code. In a new terminal, run each line separately. The project was tested with Python 3.12, Django 5.2.20 and Pillow 13.0.0.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

If the Python launcher is unavailable, use `python -m venv .venv` with Python 3.12. Open [the store](http://127.0.0.1:8000/). Press Ctrl+C to stop the server. For later visits, repeat only the last command.

On macOS or Linux, use `python3.12 -m venv .venv` and replace the Windows Python path with `.venv/bin/python`.

The first migration creates the catalog. Each new installation has its own empty customer and order history. A local development key is generated automatically. Keep the key, database and uploaded images private.

## Try the store

1. Open a collection, switch to CNY and search for a jacket. Prices in USD and CNY are set separately in the catalog.
2. Open a product, choose a size and add it to the cart. Use the heart to save an item. Register a test account when prompted.
3. At checkout, try a declined payment, then an approved payment. Open the account menu and choose **My orders**.
4. To manage orders, stop the server, run the following commands and open [Django admin](http://127.0.0.1:8000/admin/) in a private browser window. Enter a new admin password twice. The terminal hides keystrokes.

```powershell
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
```

Change the order status in admin, save it and refresh the customer tracking page. Admin users can also edit prices, upload product photos and hide items.

## How it works

| File | Responsibility |
| --- | --- |
| `store/models.py` | Products, wishlist entries, orders and order lines |
| `store/views.py` | Catalog, product pages and session cart |
| `store/discovery.py` | Bilingual search, filters, price sorting and recommendations |
| `store/accounts.py` | Registration, login and saved items |
| `store/orders.py` | Checkout, price checks, order history and tracking |
| `store/templates/store/` | Server-rendered pages |
| `store/static/store/` | Styles, scripts and sample photos |

Recommendations rank visible products by department, collection, shared name words and price similarity. This uses fixed rules and requires no training data.

## Repository structure

```text
config/           Django settings and URL routing
store/            Application logic, models, admin and tests
  migrations/     Database schema and sample catalog
  templates/      Storefront and account pages
  static/         Stylesheets, JavaScript and sample images
docs/             Storefront screenshot and testing guide
manage.py         Django management entry point
requirements.txt  Python dependencies
```

## Tests and scope

See [Testing](docs/testing.md) for verification commands and a manual checklist. Sample image sources appear in [CREDITS.txt](CREDITS.txt) and [EDITORIAL.txt](EDITORIAL.txt).

This local demo has debug mode enabled. Checkout simulates payment outcomes and offers two example destinations. It never collects real card details or charges money. Staff update delivery status manually. There is no live carrier integration or stock reservation. Keep this development server local.
