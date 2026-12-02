#!/usr/bin/env python3
"""Make the web images for every product from the owner's listing images.

Usage:  python -I tools/process_images.py SHOP_FOLDER

SHOP_FOLDER is the owner's local Etsy shop folder (it is not part of this repo).
Only the listing and mockup images named in PICKS are read. Nothing else from
that folder is copied. For each product this writes to assets/products/<slug>/:
  main-800.webp        card image, 800x600
  g01-1400.webp ...    gallery images, 1400x1050 (or the source size if smaller)
  g01-240.webp ...     gallery thumbnails, 240x180
The first gallery image is the main image. Images are centre-cropped to 4:3,
metadata is stripped, and the gallery list is written to data/products.json.
Needs Pillow.
"""
import io
import json
import os
import shutil
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "products")

# Source files relative to SHOP_FOLDER. The first file is the main image.
PICKS = {
    "daily-planner-html": ("planner/daily_planner", [
        "Ruvoria_Daily_Planner_Mockup_01_v3_Workspace_2000x1500.png",
        "Ruvoria_Daily_Planner_Thumbnail_v5_Whole_preview.jpg",
        "Ruvoria_Daily_Planner_Mockup_02_v3_Workspace_2000x1500.png",
        "Ruvoria_Daily_Planner_Mockup_05_v3_Workspace_2000x1500.png",
        "Ruvoria_Daily_Planner_Mockup_07_v3_Workspace_2000x1500.png",
        "Ruvoria_Daily_Planner_Mockup_03_v3_Workspace_2000x1500.png",
        "Ruvoria_Daily_Planner_Mockup_11_v4_New_preview.jpg",
        "Ruvoria_Daily_Planner_Mockup_13_v4_New_preview.jpg",
    ]),
    "weekly-meal-planner-html": ("planner/mail planner", [
        "Mockup_Weekly_Meal_Plan_Latest_preview.jpg",
        "Ruvoria_Meal_Planner_Thumbnail_Etsy_2000x1500.png",
        "Mockup_Dashboard_preview.jpg",
        "Mockup_Calendar_preview.jpg",
        "Mockup_Grocery_List_preview.jpg",
        "Mockup_Recipes_preview.jpg",
        "Mockup_Pantry_preview.jpg",
        "Mockup_Themes_preview.jpg",
    ]),
    "biweekly-budget-planner-html": ("planner/bi_weekly_budget_planner_html/mockup", [
        "biweekly-budget-planner-app-laptop-mockup.png",
        "biweekly-budget-planner-html-paycheck-app.png",
        "biweekly-budget-planner-all-14-pages-overview.png",
        "biweekly-budget-planner-safe-to-spend-dashboard.png",
        "biweekly-budget-planner-paycheck-plan-bill-tracker.png",
        "biweekly-budget-planner-savings-goals-debt-payoff.png",
        "biweekly-budget-planner-click-to-dashboard-flow.png",
        "biweekly-budget-planner-six-color-themes.png",
    ]),
    "fresh-start-habit-tracker": ("planner/traker", [
        "Ruvoria_Fresh_Start_Mockup_01_v4_preview_hq.jpg",
        "Ruvoria_Fresh_Start_Mockup_02_v4_preview_hq.jpg",
        "Ruvoria_Fresh_Start_Mockup_03_v4_preview_hq.jpg",
        "Ruvoria_Fresh_Start_Mockup_08_v4_preview_hq.jpg",
        "Ruvoria_Fresh_Start_Mockup_07_v4_preview_hq.jpg",
        "Ruvoria_Fresh_Start_Mockup_05_v4_preview_hq.jpg",
        "Ruvoria_Fresh_Start_Mockup_12_v4_preview_hq.jpg",
        "Ruvoria_Fresh_Start_Mockup_11_v4_preview_hq.jpg",
    ]),
    "debt-payoff-tracker": ("planner/debit_payoff_Planner", [
        "Ruvoria Debt Payoff Planner Mockup.png",
        "02-mockup-payoff-plan.png",
        "Ruvoria Debt Progress Desk Scene.png",
        "04-mockup-my-debts.png",
        "Ruvoria Debt Planner in Pink.png",
        "07-mockup-payment-log.png",
        "Ruvoria Monthly Finance Planner.png",
        "09-mockup-settings-midnight.png",
    ]),
    "biweekly-budget-planner-pdf": ("planner/biweekly_budget_planner_pdf/MOCKUP", [
        "ruvoria-biweekly-budget-planner-financial-goals-lifestyle-mockup.png",
        "ruvoria-biweekly-budget-planner-18-page-printable-fillable-pdf-mockup.png",
        "ruvoria-biweekly-budget-planner-all-18-pages-inside-preview.png",
        "ruvoria-biweekly-budget-planner-paycheck-1-and-2-planning.png",
        "ruvoria-biweekly-budget-planner-fillable-pdf-mobile-laptop-preview.png",
        "ruvoria-biweekly-budget-planner-printable-fillable-instant-download.png",
        "ruvoria-biweekly-budget-planner-printable-vs-fillable-pdf-comparison.png",
        "ruvoria-biweekly-budget-planner-18-pages-overview.png",
    ]),
    "biweekly-budget-planner-1-page-pdf": ("planner/bi_weekly_paycheck_1page", [
        "biweekly-budget-planner-paycheck-split-focus-2000x1500.png",
        "biweekly-budget-planner-fillable-preview-2000x1500.png",
        "biweekly-budget-planner-print-binder-2000x1500.png",
        "biweekly-budget-planner-filled-example-2000x1500.png",
        "biweekly-budget-planner-how-to-use-start-here-2000x1500.png",
        "biweekly-budget-planner-size-comparison-2000x1500.png",
        "biweekly-budget-planner-what-is-included-2000x1500.png",
        "biweekly-budget-planner-thumbnail-1-page-edition-2000x1500.png",
    ]),
    "monthly-budget-planner-pdf": ("planner/Monthly_budget_planner_pdf/mockup", [
        "ruvoria-monthly-budget-planner-printable-fillable-pdf-us-letter-a4..jpg",
        "ruvoria-monthly-budget-planner-15-page-printable-fillable-us-letter-a4.png",
        "ruvoria-monthly-budget-planner-whats-included-15-page-printable-fillable-pdf.png",
        "ruvoria-monthly-budget-planner-all-15-pages-printable-fillable-pdf.png",
        "ruvoria-bill-payment-subscription-tracker-monthly-budget-planner.png",
        "ruvoria-financial-goals-tracker-printable-budget-planner-pdf.png",
        "ruvoria-no-spend-challenge-printable-budget-savings-tracker.png",
        "ruvoria-savings-goal-debt-payoff-tracker-printable-fillable-pdf.png",
    ]),
    "dinosaur-coloring-activity-pack-40": ("coloring_Book/dianosoure_coloring page", [
        "dinosaur-coloring-activity-pack-flat-lay.png",
        "dinosaur-coloring-activity-pack-color-reference.png",
        "dinosaur-coloring-activity-pack-color-by-number.png",
        "dinosaur-coloring-activity-pack-activities.png",
        "dinosaur-coloring-activity-pack-mazes.png",
        "dinosaur-coloring-activity-pack-print-color.png",
        "dinosaur-coloring-activity-pack-word-search-counting.png",
    ]),
    "dinosaur-coloring-pages-50": ("coloring_Book/50Coloring_page/mockup", [
        "dinosaur-coloring-book-50-printable-pages-black-white-color-reference.png",
        "dinosaur-coloring-book-inside-pages-color-reference-ruvoria.png",
        "50-dinosaur-coloring-pages-printable-pdf-color-reference.png",
        "dinosaur-coloring-book-inside-pages-color-reference-printable.png",
        "dinosaur-coloring-book-whats-included-50-printable-pages.png",
        "dinosaur-coloring-pages-kids-bold-outline-printable-ruvoria.png",
        "printable-dinosaur-coloring-pages-print-at-home-kids.png",
        "50-dinosaur-coloring-pages-printable-kids-activity.png",
    ]),
    "new-year-2027-coloring-activity-pack-40": ("coloring_Book/Happy_new_year", [
        "2027-new-year-coloring-activity-pack-flat-lay-2000x1500.png",
        "2027-new-year-coloring-activity-pack-color-reference-2000x1500.png",
        "2027-new-year-coloring-activity-pack-color-by-number-2000x1500.png",
        "2027-new-year-coloring-activity-pack-activities-2000x1500.png",
        "2027-new-year-coloring-activity-pack-mazes-2000x1500.png",
        "2027-new-year-coloring-activity-pack-print-color-2000x1500.png",
        "2027-new-year-coloring-activity-pack-word-search-2000x1500.png",
    ]),
    "cute-cats-coloring-pages-50": ("coloring_Book/cute cats", [
        "cute-cats-mockup-1-book-on-desk-2000x1500.png",
        "cute-cats-coloring-pages-mom-child-coloring-2000x1500.png",
        "cute-cats-mockup-3-flat-lay-2000x1500.png",
        "cute-cats-mockup-5-pages-fan-2000x1500.png",
        "cute-cats-mockup-2-child-coloring-2000x1500.png",
        "cute-cats-mockup-4-bw-and-color-2000x1500.png",
        "cute-cats-thumbnail-2-bw-vs-color-2000x1500.png",
        "cute-cats-thumbnail-1-cover-style-milo-2000x1500.png",
    ]),
    "alphabet-a-z-animal-coloring": ("coloring_Book/a-z-coloring page/mockup", [
        "a-z animal alphabet.jpg",
        "big-adventure.jpg",
        "colorful-alimal-preferance.jpg",
        "color-it-your-way.jpg",
        "let's-color-the-alphabet.jpg",
        "meet-all-26-animal.jpg",
        "what's-include.jpg",
        "more-then-just-coloring.jpg",
    ]),
}

CARD = (800, 600, 78, 68 * 1024)
FULL = (1400, 1050, 80, 150 * 1024)   # width, height, start quality, byte cap
THUMB = (240, 180, 70)


def find(folder, name):
    """Return the path to name inside folder or its one-level 'New folder' copy."""
    for sub in ("", "New folder"):
        p = os.path.join(folder, sub, name)
        if os.path.isfile(p):
            return p
    raise SystemExit(f"missing source image: {name}")


def crop43(im):
    w, h = im.size
    if w * 3 > h * 4:
        nw = h * 4 // 3
        x = (w - nw) // 2
        im = im.crop((x, 0, x + nw, h))
    elif w * 3 < h * 4:
        nh = w * 3 // 4
        y = (h - nh) // 2
        im = im.crop((0, y, w, y + nh))
    return im


def save(im, path, size, quality, cap=None):
    w, h = size
    if im.width > w:
        im = im.resize((w, h), Image.LANCZOS)
    while True:
        buf = io.BytesIO()
        im.save(buf, "WEBP", quality=quality, method=6)  # no exif or icc passed: metadata is stripped
        if cap is None or buf.tell() <= cap or quality <= 55:
            break
        quality -= 4
    with open(path, "wb") as fh:
        fh.write(buf.getvalue())
    return im.size


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    src_root = sys.argv[1]
    data_path = os.path.join(ROOT, "data", "products.json")
    with open(data_path, encoding="utf-8") as fh:
        data = json.load(fh)
    by_slug = {p["slug"]: p for p in data["products"]}
    total = 0
    for slug, (folder, files) in PICKS.items():
        prod = by_slug[slug]
        out = os.path.join(OUT, slug)
        shutil.rmtree(out, ignore_errors=True)
        os.makedirs(out)
        gallery = []
        n = len(files)
        for i, name in enumerate(files, 1):
            im = crop43(Image.open(find(os.path.join(src_root, *folder.split("/")), name)).convert("RGB"))
            if i == 1:
                save(im, os.path.join(out, "main-800.webp"), CARD[:2], CARD[2], CARD[3])
            full = f"g{i:02d}-1400.webp"
            fw, fh_ = save(im, os.path.join(out, full), FULL[:2], FULL[2], FULL[3])
            thumb = f"g{i:02d}-240.webp"
            save(im, os.path.join(out, thumb), THUMB[:2], THUMB[2])
            gallery.append({"full": full, "thumb": thumb, "w": fw, "h": fh_,
                            "alt": f'{prod["name"]} mockup {i} of {n}'})
        prod["images"] = {"main": "main-800.webp", "main_alt": f'{prod["name"]} mockup', "gallery": gallery}
        size = sum(os.path.getsize(os.path.join(out, f)) for f in os.listdir(out))
        total += size
        print(f"{slug}: {n} images, {size // 1024} KB, main {os.path.getsize(os.path.join(out, 'main-800.webp')) // 1024} KB")
    with open(data_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    print(f"total {total / 1024 / 1024:.2f} MB")


if __name__ == "__main__":
    main()
