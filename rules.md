# Project Rules - Ruvoria

Source: Vibe Coding Website Master Guide, Section 6 template, filled with the Ruvoria values from the skill (Part B). Full guide: https://docs.google.com/document/d/1c-eAcI0vT9cip5RVhyRsJHXQypa3xdbA/edit
Brief: https://docs.google.com/document/d/1hsaOk9z2NBH0hh1h2y1_1lDbdFw0onW7/edit

## Brand
- Primary colour: #793749 (maroon)
- Secondary colour: #F0ACBF (pink)
- Contrast 4.5:1 on every text and button pair. Never light text on maroon. No other brand shade.
- Background: white or off-white (exact off-white hex Pending, 2 options shown to the owner)
- Text: dark charcoal (exact hex Pending, 2 options shown to the owner)
- Fonts: Inter for body, Poppins for headings (suggestion, owner gives the final choice)
- Button border radii: 8px / 12px
- Button padding: 12-14px vertical, 20-24px horizontal
- Button height on mobile: 44-48px
- Button font weight: 500 / 600
- Primary button: maroon, white text. Secondary button: pink, dark text.
- Buy on Etsy: maroon outline, or pink background with maroon text (final style Pending, 2 options shown to the owner)

## Layout
- Mobile first. Test at 390px, 864px, and 1280px.
- Mobile menu: hamburger button plus slide-in sidebar drawer from the left, dim shade behind it, background scroll locked.
- Clean minimalist layout. Products and content stay central.
- Generous padding, soft rounded corners, subtle layered shadows (shadow-sm or shadow-lg), no harsh borders.
- No generic Bootstrap or default layouts. No placeholder phrasing. No dummy text live.
- No full pill buttons, except small badges.

## Code
- Static site. No database (no accounts, logins, comments, or on-site checkout).
- Never hardcode secrets. Use .env, add it to .gitignore, keep .env.example with names only.
- Semantic HTML. Clean structure. prd.md is the single source of truth.
- Commit to GitHub often. Deploy on staging first, then attach the domain.

## SEO
- Unique title tag (under 60 characters) and meta description (under 155) on every page.
- Clear H1 / H2 / H3 structure. One H1 per page.
- Alt text on every image.
- robots.txt, XML sitemap, canonical tags, JSON-LD structured data.
- Images in WebP, compressed, lazy loaded.
- One keyword per product, one Etsy link per product.

## Content
- English. Target market USA first.
- No em dashes anywhere. Short, direct sentences. No invented prices, dates, links, or numbers. Anything unverified is Pending.
- Never reuse Etsy thumbnails. Website-tailored mockups only.
- Icons and logo: SVG only. No PNG, JPG, WebP, GIF, or ICO icons. The logo and favicon are SVG.

## How to work
- Build one section at a time. Test locally after each section.
- Give component-level details in every prompt. Never say only "make it look nice".
- Run the Python checks, then the Playwright CLI checks, then the audit prompt before delivery.
- Audit prompt: "Do a deep UI/UX audit, performance audit, and code cleanup on this project. Identify any generic styling, cramped spacing, or default component blocks, and provide actionable fixes to make it look completely hand-crafted and professional."
