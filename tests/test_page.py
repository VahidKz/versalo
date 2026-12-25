"""Checks the Versalo page in a real browser.

Usage: python tests/test_page.py URL [SCREENSHOT_FOLDER]
"""
import sys
from datetime import datetime
from pathlib import Path

from playwright.sync_api import sync_playwright

SCREENS = [(320, 640), (390, 844), (768, 1024), (1280, 860)]

HEAD_TAGS = [
    "title",
    "link[rel=canonical]",
    "meta[name=description]",
    'meta[property="og:title"]',
    'meta[property="og:description"]',
    'meta[property="og:image"]',
]

WRONG_EMAILS = [
    "anna",
    "anna@",
    "@shop.com",
    "anna@shop",
    "a b@shop.com",
    "anna@shop..com",
    "anna@@shop.com",
]

# Visit day -> the Friday the page should promise (at least two days away)
FRIDAYS = {
    datetime(2026, 12, 28, 12): "Friday, January 1",  # Monday
    datetime(2026, 12, 30, 12): "Friday, January 1",  # Wednesday
    datetime(2026, 12, 31, 12): "Friday, January 8",  # Thursday: tomorrow is too soon
    datetime(2027, 1, 1, 12): "Friday, January 8",  # Friday
    datetime(2027, 1, 3, 12): "Friday, January 8",  # Sunday
}

EXPECTED_DATA_LAYER = [{"event": "generate_lead", "plan": "starter"}]

failed = 0


def check(name, passed, detail=""):
    global failed
    if not passed:
        failed += 1
    print("PASS" if passed else "FAIL", name, "" if passed else detail)


def test_layout(page, width):
    content_width = page.evaluate("document.documentElement.scrollWidth")
    check(f"{width}px: no sideways scrolling", content_width <= width, content_width)


def test_content(page):
    headlines = page.locator("h1").all_inner_texts()
    check("headline is exact", headlines == ["Sell in 30 languages by Friday"], headlines)
    check("three benefits", page.locator(".benefits li").count() == 3)

    pricing = page.locator("#pricing").inner_text()
    check("pricing card", "Starter" in pricing and "$19/month" in pricing, pricing)

    for tag in HEAD_TAGS:
        check(f"head has one {tag}", page.locator(f"head {tag}").count() == 1)


def test_language_label(page):
    page.click("[data-lang=de]")
    check("German product name", page.locator("#p-name").inner_text() == "Leinenschürze")
    page.click("[data-lang=fa]")
    check("Persian reads right to left", page.locator("#product").get_attribute("dir") == "rtl")
    page.click("[data-lang=en]")


def test_friday_date(browser, url):
    for today, expected in FRIDAYS.items():
        page = browser.new_page()
        page.clock.set_fixed_time(today)
        page.goto(url)
        shown = page.locator("#friday").inner_text()
        check(f"visit on {today:%A %d %B}: promises {expected}", shown == expected, shown)
        page.close()


def test_form_errors(page):
    name_error = page.locator("#name-error")
    email_error = page.locator("#email-error")
    submit = page.locator("#form button")

    submit.click()
    check("empty form: both errors show", name_error.is_visible() and email_error.is_visible())

    page.fill("#name", "   ")
    submit.click()
    check("only spaces as a name: error shows", name_error.is_visible())

    page.fill("#name", "Anna")
    check("name error goes away once fixed", not name_error.is_visible())

    for email in WRONG_EMAILS:
        page.fill("#email", email)
        submit.click()
        check(f"wrong email {email!r}: error shows", email_error.is_visible())

    data_layer = page.evaluate("window.dataLayer")
    check("no event after wrong input", data_layer == [], data_layer)


def test_signup(page):
    page.evaluate("window.stillSamePage = true")  # a reload would remove this
    page.fill("#name", "<b>Anna</b>")
    page.fill("#email", "anna.b+x@mail.shop.co.uk")

    # Submit twice in a row, like a double click
    page.evaluate("""() => {
        const form = document.getElementById("form");
        form.requestSubmit();
        form.requestSubmit();
    }""")

    check("success message replaces the form",
          page.locator("#done").is_visible() and not page.locator("#form").is_visible())
    check("no page reload", page.evaluate("window.stillSamePage === true"))
    check("HTML in the name stays plain text", page.locator("#done b").count() == 0)

    data_layer = page.evaluate("window.dataLayer")
    check("exactly one correct event", data_layer == EXPECTED_DATA_LAYER, data_layer)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    url = sys.argv[1]
    screenshots = Path(sys.argv[2]) if len(sys.argv) > 2 else None

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome")
        for width, height in SCREENS:
            page = browser.new_page(viewport={"width": width, "height": height})
            errors = []
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(url)

            test_layout(page, width)
            if screenshots:
                screenshots.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=screenshots / f"page-{width}.png", full_page=True)

            if width == 390:
                test_content(page)
                test_language_label(page)
                test_form_errors(page)
                test_signup(page)

            check(f"{width}px: no console errors", not errors, errors)
            page.close()

        test_friday_date(browser, url)
        browser.close()

    print(f"\n{failed} failed" if failed else "\nAll checks passed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
