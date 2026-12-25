# Versalo landing page

[![checks](https://github.com/VahidKz/versalo/actions/workflows/checks.yml/badge.svg)](https://github.com/VahidKz/versalo/actions/workflows/checks.yml)

A one-page landing page for a fictional product, built as a work sample: https://vahidkz.github.io/versalo/

Everything is in `index.html`: no framework, no build step, no outside files.

## What it does

- The form checks the name and email in the browser and pushes one `generate_lead` event to `dataLayer` when both are right. It does not send or store anything.
- The headline promises "by Friday", so the page names the date. It is always at least two days away, so there is time to read the translations.
- Tapping a language in the label shows the same product in that language, right to left for Persian.

## How it is checked

On every push, GitHub opens the page in Chrome and runs `tests/test_page.py`, and Lighthouse fails the build if mobile performance is under 90. The same checks run on the live page every morning.

To run the test yourself (Python, Playwright and Chrome needed):

```
python tests/test_page.py https://vahidkz.github.io/versalo/
```

Add a folder name at the end to save screenshots.

## Not covered

- Only Chrome is tested, not Safari or Firefox.
- The sample translations need a native speaker before real use.
- There is no server. A real version must check the form again on the server.
