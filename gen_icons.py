#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gen_icons.py
------------
產生「探索大阪」PWA 所需的所有圖示檔案（icons/ 資料夾）。

用法：
    python3 gen_icons.py

需求套件：
    pip install pillow --break-system-packages

會產生：
    icons/icon-72x72.png
    icons/icon-96x96.png
    icons/icon-128x128.png
    icons/icon-144x144.png
    icons/icon-152x152.png
    icons/icon-192x192.png
    icons/icon-384x384.png
    icons/icon-512x512.png
    icons/icon-maskable-192x192.png
    icons/icon-maskable-512x512.png
    icons/apple-touch-icon.png (180x180)
    icons/favicon-32x32.png
    icons/favicon-16x16.png
    icons/favicon.ico
"""

import math
import os

from PIL import Image, ImageDraw

# ---- 品牌色彩（與 index.html 的 Tailwind 設定一致） ----
OSAKA_RED = (230, 0, 18)       # #E60012
SAKURA_PINK = (255, 209, 220)  # #FFD1DC
DARK_GRAY = (45, 45, 45)       # #2D2D2D
WHITE = (255, 255, 255)

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons")

# 一般（非 maskable）圖示尺寸
ICON_SIZES = [72, 96, 128, 144, 152, 192, 384, 512]
# maskable 圖示尺寸（Android 自適應圖示需要，圖案需縮小留白避免被裁切）
MASKABLE_SIZES = [192, 512]


def draw_torii_gate(draw: ImageDraw.ImageDraw, size: int, color, safe_zone: float = 1.0):
    """
    在畫布上繪製一個簡化版的「鳥居」圖案，呼應原網站導覽列的
    <i class="fa-solid fa-torii-gate"> icon 與大阪紅主色。

    safe_zone: 0~1，圖案實際佔畫布的比例（maskable icon 需要縮小，
               避免被系統遮罩裁掉重要內容）。
    """
    cx = size / 2
    # 圖案整體寬高比參考鳥居造型
    w = size * 0.72 * safe_zone
    h = size * 0.62 * safe_zone
    top = size * 0.5 - h * 0.55
    left = cx - w / 2
    right = cx + w / 2

    leg_w = w * 0.10
    top_bar_h = h * 0.16
    second_bar_h = h * 0.09
    bar_gap = h * 0.07

    # 兩根柱子
    leg_top = top + top_bar_h + bar_gap + second_bar_h
    leg_bottom = top + h
    draw.rectangle(
        [left + w * 0.14, leg_top, left + w * 0.14 + leg_w, leg_bottom],
        fill=color,
    )
    draw.rectangle(
        [right - w * 0.14 - leg_w, leg_top, right - w * 0.14, leg_bottom],
        fill=color,
    )

    # 最上方橫樑（略寬、兩端上翹的簡化版：用一個圓角矩形代替）
    overhang = w * 0.08
    top_bar_rect = [left - overhang, top, right + overhang, top + top_bar_h]
    radius = top_bar_h * 0.5
    draw.rounded_rectangle(top_bar_rect, radius=radius, fill=color)

    # 第二條橫樑（較窄，貫穿兩柱）
    second_bar_top = top + top_bar_h + bar_gap
    draw.rectangle(
        [left + w * 0.05, second_bar_top, right - w * 0.05, second_bar_top + second_bar_h],
        fill=color,
    )

    # 中央直額束（連接兩條橫樑的短直柱，鳥居的視覺特徵之一）
    strut_w = w * 0.07
    draw.rectangle(
        [cx - strut_w / 2, top + top_bar_h, cx + strut_w / 2, second_bar_top + second_bar_h],
        fill=color,
    )


def make_icon(size: int, maskable: bool = False) -> Image.Image:
    """建立單一尺寸的圖示。"""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    if maskable:
        # maskable icon：整張畫布填滿背景色（不可透明），
        # 圖案縮小置中，預留安全邊界給系統遮罩裁切。
        draw.rectangle([0, 0, size, size], fill=OSAKA_RED)
        draw_torii_gate(draw, size, WHITE, safe_zone=0.62)
    else:
        # 一般圖示：圓角方形背景 + 白色鳥居圖案
        radius = size * 0.22
        draw.rounded_rectangle([0, 0, size, size], radius=radius, fill=OSAKA_RED)
        draw_torii_gate(draw, size, WHITE, safe_zone=0.86)

    return img


def make_favicon_ico(png_sizes=(16, 32, 48)):
    """組合多尺寸的 favicon.ico"""
    imgs = [make_icon(s) for s in png_sizes]
    ico_path = os.path.join(OUTPUT_DIR, "favicon.ico")
    imgs[0].save(
        ico_path,
        format="ICO",
        sizes=[(s, s) for s in png_sizes],
        append_images=imgs[1:],
    )
    print(f"已產生：{ico_path}")


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for size in ICON_SIZES:
        img = make_icon(size)
        path = os.path.join(OUTPUT_DIR, f"icon-{size}x{size}.png")
        img.save(path, format="PNG")
        print(f"已產生：{path}")

    for size in MASKABLE_SIZES:
        img = make_icon(size, maskable=True)
        path = os.path.join(OUTPUT_DIR, f"icon-maskable-{size}x{size}.png")
        img.save(path, format="PNG")
        print(f"已產生：{path}")

    # Apple Touch Icon（iOS 加入主畫面用，180x180，不透明背景）
    apple_icon = make_icon(180)
    apple_path = os.path.join(OUTPUT_DIR, "apple-touch-icon.png")
    apple_icon.convert("RGB").save(apple_path, format="PNG")
    print(f"已產生：{apple_path}")

    # 瀏覽器分頁用 favicon PNG
    for size in (16, 32):
        img = make_icon(size)
        path = os.path.join(OUTPUT_DIR, f"favicon-{size}x{size}.png")
        img.save(path, format="PNG")
        print(f"已產生：{path}")

    # favicon.ico（多尺寸）
    make_favicon_ico()

    print("\n全部圖示已產生完成！輸出資料夾：", OUTPUT_DIR)


if __name__ == "__main__":
    main()
