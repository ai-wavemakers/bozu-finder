#!/usr/bin/env python3
"""Generate social media images for Creator Finder launch."""

from PIL import Image, ImageDraw, ImageFont, ImageFilter
import qrcode
import os
import textwrap

OUT = os.path.dirname(os.path.abspath(__file__))

# Color scheme
BG_DARK = "#0D1117"
BG_CARD = "#161B22"
TEXT_WHITE = "#E6EDF3"
TEXT_GRAY = "#8B949E"
ACCENT_GREEN = "#3FB950"
ACCENT_BLUE = "#58A6FF"
ACCENT_ORANGE = "#D2991D"
ACCENT_PURPLE = "#A371F7"
ACCENT_RED = "#F85149"
BORDER = "#30363D"

# Try to load system fonts
def get_font(size, bold=False):
    candidates = [
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Light.ttc",
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/Library/Fonts/Arial Unicode.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/SFNSDisplay.ttf",
        "/System/Library/Fonts/SFNSText.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except:
            continue
    return ImageFont.load_default()

def draw_rounded_rect(draw, xy, radius, fill, outline=None):
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline)

def draw_text_centered(draw, text, y, font, fill, max_width=None):
    """Draw text horizontally centered. Return the y position after text."""
    bbox = draw.textbbox((0, 0), text, font=font)
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    x = (W - w) // 2
    draw.text((x, y), text, font=font, fill=fill)
    return y + h

def draw_text(draw, text, x, y, font, fill, max_width=None):
    draw.text((x, y), text, font=font, fill=fill)
    bbox = draw.textbbox((0, 0), text, font=font)
    return y + (bbox[3] - bbox[1]) + 4

# ─── Image 1: Hero ─────────────────────────────────────

W, H = 1200, 1200
img = Image.new("RGB", (W, H), BG_DARK)
draw = ImageDraw.Draw(img)

font_large = get_font(72, bold=True)
font_mid = get_font(36)
font_small = get_font(24)
font_code = get_font(22)

# Background decoration
for i in range(5):
    y = 200 + i * 200
    draw.line([(50, y), (W-50, y)], fill=BORDER, width=1)

# Top accent bar
draw.rounded_rectangle([(0, 0), (W, 8)], radius=0, fill=ACCENT_GREEN)

# Icon / Emoji
y = 60
draw_text_centered(draw, "🔍", y, get_font(100, bold=True), TEXT_WHITE)

# Title
y = 200
draw_text_centered(draw, "Creator Finder", y, get_font(80, bold=True), ACCENT_GREEN)

# Subtitle
y = 300
draw_text_centered(draw, "通用跨平台博主发现器", y, get_font(42, bold=True), TEXT_WHITE)

# Tagline
y = 370
draw_text_centered(draw, "一句话帮你在任何平台找到任何城市的博主", y, get_font(28), TEXT_GRAY)

# Example queries
y = 470
examples = [
    ('$', '"帮我找杭州的 AI Twitter 博主"', ACCENT_BLUE),
    ('$', '"小红书上海美妆博主有哪些"', ACCENT_PURPLE),
    ('$', '"硅谷科技 TikTok 博主推荐"', ACCENT_ORANGE),
    ('$', '"YouTube 上 base 日本的华人美食频道"', ACCENT_GREEN),
]

for _, query, color in examples:
    draw.text((100, y), "$", font=font_code, fill=ACCENT_GREEN)
    draw.text((130, y), query, font=font_code, fill=color)
    y += 55

# Bottom info
y = 750
draw_text_centered(draw, "🎯 不预设平台 · 不预设城市 · 不预设领域", y, get_font(30), ACCENT_ORANGE)

y = 830
draw_text_centered(draw, "Claude Code Skill · 开源 · MIT License", y, get_font(22), TEXT_GRAY)

y = 900
draw_text_centered(draw, "github.com/ai-wavemakers/creator-finder", y, get_font(26), ACCENT_BLUE)

# Bottom bar
draw.rounded_rectangle([(0, H-8), (W, H)], radius=0, fill=ACCENT_GREEN)

img.save(f"{OUT}/1_hero.png")
print("✅ 1_hero.png")

# ─── Image 2: 5-Step Workflow ──────────────────────────

W, H = 1200, 1200
img = Image.new("RGB", (W, H), BG_DARK)
draw = ImageDraw.Draw(img)

draw.rounded_rectangle([(0, 0), (W, 8)], radius=0, fill=ACCENT_BLUE)

y = 40
draw_text_centered(draw, "🔄 通用五步法", y, get_font(48, bold=True), TEXT_WHITE)

steps = [
    ("1", "解析需求", "提取 平台 · 城市 · 领域 · 粉丝阈值", ACCENT_GREEN),
    ("2", "元搜索", "WebSearch 并行搜索 GitHub/知乎/博客 已有列表", ACCENT_BLUE),
    ("3", "获取数据", "SSR抓取 / 公开API / 第三方工具 / 已有列表", ACCENT_PURPLE),
    ("4", "LLM筛选", "城市推断(公司·大学·地名) + 置信度分级", ACCENT_ORANGE),
    ("5", "输出报告", "格式化报告 + JSON数据 ✅⚠️🔍", ACCENT_RED),
]

y = 130
for num, title, desc, color in steps:
    # Card background
    card_x, card_w = 80, W - 160
    draw_rounded_rect(draw, (card_x, y, card_x + card_w, y + 130), radius=16, fill=BG_CARD, outline=BORDER)

    # Number
    num_font = get_font(48, bold=True)
    draw.text((card_x + 30, y + 20), num, font=num_font, fill=color)

    # Title
    draw.text((card_x + 100, y + 16), title, font=get_font(36, bold=True), fill=TEXT_WHITE)

    # Description
    draw.text((card_x + 100, y + 62), desc, font=get_font(22), fill=TEXT_GRAY)

    y += 160

# Bottom
y = 1000
draw_text_centered(draw, "Claude 自身就是执行引擎", y, get_font(30), ACCENT_GREEN)
draw_text_centered(draw, "WebSearch + WebFetch + Bash + LLM", y + 50, get_font(24), TEXT_GRAY)

draw.rounded_rectangle([(0, H-8), (W, H)], radius=0, fill=ACCENT_BLUE)

img.save(f"{OUT}/2_workflow.png")
print("✅ 2_workflow.png")

# ─── Image 3: Demo Output ──────────────────────────────

W, H = 1200, 1000
img = Image.new("RGB", (W, H), BG_DARK)
draw = ImageDraw.Draw(img)

draw.rounded_rectangle([(0, 0), (W, 8)], radius=0, fill=ACCENT_GREEN)

y = 40
draw_text_centered(draw, "📊 输出效果", y, get_font(48, bold=True), TEXT_WHITE)

# Terminal window
term_x, term_y, term_w, term_h = 60, 120, W - 120, H - 280
draw_rounded_rect(draw, (term_x, term_y, term_x + term_w, term_y + term_h), radius=12, fill="#000000", outline=BORDER)

# Terminal title bar
draw_rounded_rect(draw, (term_x, term_y, term_x + term_w, term_y + 40), radius=12, fill="#1E1E1E")
draw.ellipse((term_x + 20, term_y + 12, term_x + 32, term_y + 24), fill=ACCENT_RED)
draw.ellipse((term_x + 42, term_y + 12, term_x + 54, term_y + 24), fill=ACCENT_ORANGE)
draw.ellipse((term_x + 64, term_y + 12, term_x + 76, term_y + 24), fill=ACCENT_GREEN)
draw.text((term_x + 90, term_y + 8), "Terminal — creator-finder result", font=get_font(18), fill=TEXT_GRAY)

# Terminal content
term_content = [
    "╔══════════════════════════════════════════════════════════╗",
    "║  Twitter/X · 杭州 · AI 博主清单                            ║",
    "╚══════════════════════════════════════════════════════════╝",
    "📊 总计: 13 | ✅确认: 9 | ⚠️高概率: 2 | 🔍待验证: 2",
    "",
    "── ✅ 确认在杭州的博主 (9 个) ──",
    "",
    "  #1 @nmdfzf404 | 你们的小f",
    "      👥 19,979 followers | 📍 杭州",
    "      📝 全栈开发者 · 白日梦想家",
    "",
    "  #2 @fkysly | 马天翼",
    "      👥 14,180 followers | 📍 杭州",
    "      📝 Indie hacker & AI",
    "",
    "  #3 @robbinfan | 范凯",
    "      👥 12,000+ followers | 📍 杭州",
    "      📝 AIFun创始人 · 前丁香园CTO · JavaEye创办人",
    "",
    "  ...  and 10 more accounts found",
    "",
    "💾 完整结果已保存: creator_finder_results.json",
]

ty = term_y + 55
for line in term_content:
    color = ACCENT_GREEN if "══" in line or "✅" in line else (ACCENT_ORANGE if "📊" in line or "💾" in line else TEXT_WHITE)
    if "杭州" in line:
        color = ACCENT_ORANGE
    if "#1" in line or "#2" in line or "#3" in line:
        color = ACCENT_BLUE
    draw.text((term_x + 25, ty), line, font=get_font(21), fill=color)
    ty += 36

# GitHub link
y = term_y + term_h + 35
draw_text_centered(draw, "github.com/ai-wavemakers/creator-finder", y, get_font(28), ACCENT_BLUE)

draw.rounded_rectangle([(0, H-8), (W, H)], radius=0, fill=ACCENT_GREEN)

img.save(f"{OUT}/3_demo.png")
print("✅ 3_demo.png")

# ─── Image 4: QR Code + Summary ────────────────────────

W, H = 1200, 800
img = Image.new("RGB", (W, H), BG_DARK)
draw = ImageDraw.Draw(img)

draw.rounded_rectangle([(0, 0), (W, 8)], radius=0, fill=ACCENT_PURPLE)

y = 50
draw_text_centered(draw, "Creator Finder", y, get_font(64, bold=True), ACCENT_GREEN)
y = 140
draw_text_centered(draw, "开源 · 免费 · 一行命令安装", y, get_font(32), TEXT_GRAY)

# QR Code
qr = qrcode.QRCode(box_size=8, border=2)
qr.add_data("https://github.com/ai-wavemakers/creator-finder")
qr.make(fit=True)
qr_img = qr.make_image(fill_color=BG_DARK, back_color=TEXT_WHITE)
qr_img = qr_img.resize((280, 280))
img.paste(qr_img, ((W - 280) // 2, 220))

# URL below QR
y = 520
draw_text_centered(draw, "github.com/ai-wavemakers/creator-finder", y, get_font(26), ACCENT_BLUE)

# Features
features = [
    "🔄 通用五步法，适配任何平台",
    "🏷️ LLM 智能城市推断（公司/大学/地名）",
    "⚡ Twitter SSE 批量抓取（~5个/秒）",
    "📊 置信度分级输出 ✅ ⚠️ 🔍",
    "🐍 纯 Python，零依赖安装",
    "📝 Claude Code Skill，一句话触发",
]

y = 590
for f in features:
    draw_text_centered(draw, f, y, get_font(24), TEXT_WHITE)
    y += 38

draw.rounded_rectangle([(0, H-8), (W, H)], radius=0, fill=ACCENT_PURPLE)

img.save(f"{OUT}/4_qr_summary.png")
print("✅ 4_qr_summary.png")

print(f"\n所有图片已保存到: {OUT}/")
