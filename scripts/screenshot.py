# -*- coding: utf-8 -*-
"""用 Edge（Playwright）截取各页面，供课程展示与 README 使用。"""
import sys
from pathlib import Path
from urllib.parse import quote

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "screenshots"
BASE = "http://localhost:8501"
PAGES = ["首页", "市场画像", "技能图谱", "简历诊断", "岗位探索", "关于"]


def crop_bottom(path, pad=48):
    """裁掉主内容区下方的大片空白，保留 48px 边距。"""
    im = Image.open(path).convert("RGB")
    w, h = im.size
    px = im.load()
    x_start = int(w * 0.23)
    last = 0
    for y in range(h - 1, -1, -1):
        for x in range(x_start, w, 3):
            if px[x, y] != (255, 255, 255):
                last = y
                break
        if last:
            break
    im.crop((0, 0, w, min(h, last + pad))).save(path)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 3400})
        for name in PAGES:
            page.goto(f"{BASE}/?page={quote(name)}", wait_until="networkidle", timeout=60000)
            page.wait_for_timeout(5000)
            out = OUT / f"{name}.png"
            page.screenshot(path=str(out))
            crop_bottom(out)
            print(f"saved {name}.png")
        browser.close()


if __name__ == "__main__":
    sys.exit(main())
