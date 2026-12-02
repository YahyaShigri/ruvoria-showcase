# Ruvoria showcase website

Static showcase site for the Ruvoria Etsy shop (digital planners and coloring books). It shows the products and sends buyers to Etsy. No checkout, no database.

Status: all pages built, previewed locally. Domain and hosting are Pending. Not live.

## Pages
- `index.html` Home
- `shop.html` Shop, all products grouped by type
- `product/<name>.html` one page per product
- `about.html`, `contact.html`
- `privacy.html`, `terms.html`, `refund.html` (full text from `data/legal.json`, indexed and listed in the sitemap)

## How the pages are made
Product data lives in `data/products.json`. `tools/build.py` writes the shop page, the product pages, the legal pages, the shared header and footer, the homepage product grid, and `sitemap.xml`.

```
python -I tools/build.py
```

`data/site.json` lists which page groups exist. There are no prices in the data file. Prices stay off the site until the owner confirms them on Etsy.

## Preview locally
```
python -I -m http.server 3000 --bind 127.0.0.1
```
Then open http://127.0.0.1:3000/

## Credits
Social icons in `assets/icons/` are the official brand icons from Simple Icons (https://simpleicons.org), CC0. `tools/build.py` inlines them in maroon.

## Project rules
See `rules.md` and `prd.md`. Brand: maroon `#793749`, pink `#F0ACBF`. Icons and the logo are SVG only. No em dashes.

## Pending
Domain (canonical, sitemap and JSON-LD use `https://ruvoria.com/` as a placeholder), hosting, prices, 4 Etsy listing links (Cute Cats, Biweekly 1-page PDF, Monthly PDF, Fresh Start), legal text, contact form (Formspree ID), final logo, product mockups.
