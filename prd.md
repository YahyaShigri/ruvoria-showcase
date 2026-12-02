# PRD - Ruvoria Showcase Website

## 1. Vision
Ruvoria is an Etsy shop selling digital planners and coloring books. The website is a showcase first. It shows the products and sends buyers to Etsy to purchase. No on-site checkout at first. Built with vibe coding, not WordPress. Static, no database.

## 2. Scope of this build
Homepage only, built and previewed locally. The domain is Pending (Ruvoria.com not checked), so nothing goes live yet.

Later pages: Shop / Products, About, Contact / Support, Legal (Privacy, Terms, Refund), product pages at /product/..., blog at /blog/.

## 3. User stories
- As a buyer, I want to see all Ruvoria products in one place so that I can pick the one I need.
- As a buyer, I want one clear button to the Etsy listing so that I can buy without searching.
- As a phone visitor, I want a menu that opens as a drawer so that I can move around easily with one hand.
- As a visitor from search, I want a direct answer near the top so that I know what Ruvoria sells.

## 4. Acceptance criteria
- Homepage has one H1, a 2 sentence direct answer under it, and one primary call to action.
- Every product card has a Buy on Etsy button. Cards with a Pending listing link go to the Etsy shop page, never to another product.
- At 390px: menu closed by default, hamburger opens a drawer from the left, shade closes it, page behind does not scroll.
- Checks pass: check_html, check_mobile, check_seo, validate_data (run_all.py returns PASS).
- No console errors at 390px, 864px, and 1280px.
- No prices on the page until confirmed on Etsy.

## 5. Design
Maroon #793749, pink #F0ACBF, white or off-white background, dark charcoal text, Inter body, Poppins headings, radii 8px and 12px. See rules.md.

## 6. Pending (owner decides)
Domain, off-white hex, charcoal hex, Buy on Etsy style, font pairing, product mockups, contact form method (Formspree suggested), legal page content, prices to display, 4 Etsy listing links (Cute Cats, Biweekly 1-page PDF, Monthly PDF, Fresh Start).
