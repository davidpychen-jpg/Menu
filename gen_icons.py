#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
 gen_icons.py — 產生「阿明師鑊氣熱炒」PWA 所需的全部 App Icon
============================================================
用法：
    pip install pillow
    python gen_icons.py

會在腳本所在目錄下建立 icons/ 資料夾，產出以下檔案：
    icon-72x72.png
    icon-96x96.png
    icon-128x128.png
    icon-144x144.png
    icon-152x152.png
    icon-180x180.png   (Apple Touch Icon)
    icon-192x192.png
    icon-384x384.png
    icon-512x512.png
    icon-192x192-maskable.png
    icon-512x512-maskable.png

設計說明：
- 背景使用品牌橘色（呼應網站的 brand 色票 #ea580c / #c2410c）
- 圖案為簡化的「火焰」剪影，象徵「鑊氣十足、大火快炒」
- maskable 版本額外保留安全邊界（圖案縮小置中），符合 PWA
  maskable icon 規範，避免在圓形/圓角遮罩下被裁掉重要內容
- 純粹用 Pillow 向量繪圖產生，不依賴任何外部字型或圖片檔案，
  可在任何有安裝 Pillow 的環境重新產生，方便日後替換品牌顏色。
"""

import os
from PIL import Image, ImageDraw

# ── 品牌色票（對應網站 tailwind.config 的 brand 顏色）──
BG_COLOR_TOP    = (234, 88, 12)    # brand DEFAULT #ea580c
BG_COLOR_BOTTOM = (194, 65, 12)    # brand dark    #c2410c
FLAME_COLOR     = (255, 255, 255)  # 白色火焰
FLAME_INNER     = (255, 237, 213)  # brand light #ffedd5，火焰內層

# ── 一般圖示尺寸 ──
STANDARD_SIZES = [72, 96, 128, 144, 152, 180, 192, 384, 512]
# ── 需要額外產生 maskable 版本的尺寸 ──
MASKABLE_SIZES = [192, 512]

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icons')


def make_background(size):
    """畫一個由上到下漸層的圓角背景正方形"""
    img = Image.new('RGB', (size, size), BG_COLOR_TOP)
    draw = ImageDraw.Draw(img)

    for y in range(size):
        ratio = y / size
        r = int(BG_COLOR_TOP[0] + (BG_COLOR_BOTTOM[0] - BG_COLOR_TOP[0]) * ratio)
        g = int(BG_COLOR_TOP[1] + (BG_COLOR_BOTTOM[1] - BG_COLOR_TOP[1]) * ratio)
        b = int(BG_COLOR_TOP[2] + (BG_COLOR_BOTTOM[2] - BG_COLOR_TOP[2]) * ratio)
        draw.line([(0, y), (size, y)], fill=(r, g, b))

    # 圓角遮罩（一般 icon 用圓角矩形，比較像 App Icon）
    radius = int(size * 0.18)
    mask = Image.new('L', (size, size), 0)
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.rounded_rectangle([(0, 0), (size - 1, size - 1)], radius=radius, fill=255)

    result = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    result.paste(img, (0, 0), mask)
    return result


def flame_polygon(size, scale=1.0, offset_y=0.0):
    """
    產生一個簡化的火焰剪影多邊形座標（0~1 標準化座標，再依 size 換算）。
    scale：整體縮放比例（maskable 版本需要縮小，避免被圓形遮罩裁到）
    offset_y：整體垂直位移（微調視覺置中）
    """
    points_norm = [
        (0.50, 0.06), (0.63, 0.24), (0.74, 0.34),
        (0.80, 0.52), (0.70, 0.62), (0.66, 0.50),
        (0.70, 0.72), (0.60, 0.90), (0.50, 0.96),
        (0.40, 0.90), (0.30, 0.72), (0.34, 0.50),
        (0.30, 0.62), (0.20, 0.52), (0.26, 0.34),
        (0.37, 0.24),
    ]

    cx, cy = 0.5, 0.52
    points = []
    for (x, y) in points_norm:
        nx = cx + (x - cx) * scale
        ny = cy + (y - cy) * scale + offset_y
        points.append((nx * size, ny * size))
    return points


def draw_flame(img, size, maskable=False):
    draw = ImageDraw.Draw(img)
    scale = 0.62 if maskable else 0.86  # maskable 版本縮小，保留安全邊界

    # 外層火焰（白色）
    outer_pts = flame_polygon(size, scale=scale)
    draw.polygon(outer_pts, fill=FLAME_COLOR)

    # 內層小火焰（淺橘色，增加層次感）
    inner_pts = flame_polygon(size, scale=scale * 0.55, offset_y=size * 0.08 / size)
    draw.polygon(inner_pts, fill=FLAME_INNER)

    return img


def generate_icon(size, maskable=False):
    if maskable:
        # maskable icon 規範：整張畫布都要有背景色鋪滿（不能用圓角/透明），
        # 讓作業系統自行套用圓形/圓角/水滴等遮罩
        img = Image.new('RGBA', (size, size), (*BG_COLOR_TOP, 255))
        draw = ImageDraw.Draw(img)
        for y in range(size):
            ratio = y / size
            r = int(BG_COLOR_TOP[0] + (BG_COLOR_BOTTOM[0] - BG_COLOR_TOP[0]) * ratio)
            g = int(BG_COLOR_TOP[1] + (BG_COLOR_BOTTOM[1] - BG_COLOR_TOP[1]) * ratio)
            b = int(BG_COLOR_TOP[2] + (BG_COLOR_BOTTOM[2] - BG_COLOR_TOP[2]) * ratio)
            draw.line([(0, y), (size, y)], fill=(r, g, b, 255))
    else:
        img = make_background(size)

    draw_flame(img, size, maskable=maskable)
    return img


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for size in STANDARD_SIZES:
        icon = generate_icon(size, maskable=False)
        filename = f'icon-{size}x{size}.png'
        icon.save(os.path.join(OUTPUT_DIR, filename))
        print(f'✅ 已產生 {filename}')

    for size in MASKABLE_SIZES:
        icon = generate_icon(size, maskable=True)
        filename = f'icon-{size}x{size}-maskable.png'
        icon.save(os.path.join(OUTPUT_DIR, filename))
        print(f'✅ 已產生 {filename}')

    print(f'\n全部圖示已產生完成，位於：{OUTPUT_DIR}')


if __name__ == '__main__':
    main()
