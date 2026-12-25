# Versalo landing page

A one-page landing page for a fictional product, built as a work sample. Everything is in `index.html`: no framework, no build step, no outside files.

The form checks the name and email in the browser and pushes one `generate_lead` event to `dataLayer` when both are right. It does not send or store anything.

Test it (Python, Playwright and Chrome needed):

```
python tests/test_page.py https://vahidkz.github.io/versalo/
```

The test opens the page at 320, 390, 768 and 1280 px, checks for sideways scrolling and console errors, tries empty and wrong form values, and checks that a double submit still gives one event. Add a folder name at the end of the command to save screenshots there.
