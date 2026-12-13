"""Run with Playwright Chromium. Set CHROME_PATH to use an installed browser."""

from pathlib import Path
import os, sys
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get("CHROME_PATH"))
    for width in (1440, 390):
        page = b.new_page(viewport={"width": width, "height": 960})
        page.set_default_timeout(6000)
        errors = []
        page.on("pageerror", lambda e: errors.append(e))
        page.goto((root / "site/index.html").as_uri())

        def nav(i):
            page.locator("nav button").nth(i).click()

        def expect(s):
            assert s in page.inner_text("#view"), (s, page.inner_text("#view")[:300])

        for i, name in enumerate(
            "overview customers trends products failures risk scenario allocation guide".split()
        ):
            nav(i)
            assert page.evaluate(
                "document.documentElement.scrollWidth<=innerWidth"
            ), name
            assert not errors, errors
            assert not any(
                t in page.inner_text("#view") for t in ["NaN", "undefined", "Infinity"]
            )
            if width == 1440 and "--capture" in sys.argv:
                page.screenshot(path=root / "assets" / (name + ".png"), full_page=True)
            if i < 8:
                with page.expect_download() as d:
                    page.click("#export")
                assert d.value.path().stat().st_size > 12
        nav(0)
        expect("29.02%")
        page.select_option("#city", "Vadodara")
        expect("27.78%")
        page.select_option("#month", "Mar")
        expect("Selected month")
        nav(1)
        page.select_option("#sort", "Orders")
        expect("Chain performance")
        nav(2)
        page.select_option("#metric", "On time")
        expect("Daily on time")
        nav(3)
        page.select_option("#cat", "Food")
        expect("AM Biscuits")
        page.click("#reset")
        expect("457,779")
        nav(4)
        expect("9,522")
        nav(5)
        expect("451")
        page.select_option("#slots", "100")
        expect("1,761")
        nav(6)
        expect("43.81%")
        for k in ["late", "short"]:
            page.locator("#" + k).press("End")
        expect("100.00%")
        for k in ["late", "short"]:
            page.locator("#" + k).press("Home")
        expect("29.02%")
        nav(7)
        expect("8,167")
        page.locator("#budget").press("End")
        expect("19,435")
        assert not errors, errors
        print(
            width,
            "px. All nine views, filters, eight CSV downloads and scenarios passed.",
        )
        page.close()
    b.close()
