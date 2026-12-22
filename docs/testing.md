# Verification guide

From the extracted project folder, run these commands in a VS Code terminal after installing the dependencies.

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe manage.py test
```

Expect zero system check issues, no pending model changes and 16 passing tests. Django creates a separate test database, then removes it. The suite covers the catalog, admin changes, customer accounts, wishlists, session cart, search, recommendations, checkout, orders and collection links.

## Verification of the published source

The source was checked in a Python 3.12 environment with Django 5.2.20 before publication. The Django system check reported no issues, the migration dry run detected no pending changes, and all 16 automated tests passed. The browser checklist below is provided for manual verification; it was not re-run during publication.

## Browser checklist

| Action | Expected result |
| --- | --- |
| Cycle through three homepage slides | The arrows return to the first slide |
| Select each collection on a fresh installation | Two matching items appear per collection |
| Search for black jacket and sort by ascending price | Two items appear with the zip jacket first |
| Filter the results to women | One item remains |
| Switch to Chinese and CNY | Chinese labels and yuan prices appear |
| Save a product, sign out and sign back in | The saved product remains in the wishlist |
| Choose the camel coat in USD, size M, quantity two | The subtotal is $498 |
| Decline the simulated payment | No order is created and the cart remains available |
| Approve the simulated payment | One order appears in order history and the cart is empty |
| Update the order in admin and refresh the customer page | The new stage appears |

The item counts and prices assume the original sample catalog. Check both desktop and narrow screens. Use a disposable local account.
