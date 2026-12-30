#!/usr/bin/env python3
"""
Liquid Glass Icon Pack Asset Generator — v3.0.0 (Exact Reference Clear Glass)
Crafted to match the user's iOS 26 Clear Liquid Glass Light & Dark screenshots:
- Surgical thin diagonal Fresnel rim (bright top-left & bottom-right catch, invisible flanks)
- Day: ultra-transparent clear crystal glass (wallpaper shines right through)
- Night: deep smoked obsidian clear glass (seamless dark lens aesthetic)
- Sculptural 3D frosted white-to-silver monochrome glyphs (ZERO color anywhere)
"""
import json
import math
import zipfile
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT = Path("/home/antigravity/LiquidGlassIconPack")
RES = ROOT / "src" / "main" / "res"
DAY_DIR = RES / "drawable-nodpi"
NIGHT_DIR = RES / "drawable-night-nodpi"
SVG_DAY_DIR = ROOT / "export" / "svg" / "day"
SVG_NIGHT_DIR = ROOT / "export" / "svg" / "night"
PNG_DAY_DIR = ROOT / "export" / "png" / "day"
PNG_NIGHT_DIR = ROOT / "export" / "png" / "night"
WALL_EXPORT_DIR = ROOT / "export" / "wallpapers"
MASK_EXPORT_DIR = ROOT / "export" / "masks"
PREVIEW_DIR = ROOT / "preview"

for d in [DAY_DIR, NIGHT_DIR, SVG_DAY_DIR, SVG_NIGHT_DIR, PNG_DAY_DIR, PNG_NIGHT_DIR,
          WALL_EXPORT_DIR, MASK_EXPORT_DIR, PREVIEW_DIR]:
    d.mkdir(parents=True, exist_ok=True)


def squircle_path(cx, cy, r, n=4.6, steps=128):
    """Continuous-curve Apple-style superellipse squircle."""
    pts = []
    for i in range(steps):
        t = (2 * math.pi * i) / steps
        ct, st = math.cos(t), math.sin(t)
        x = cx + r * (abs(ct) ** (2 / n)) * (1 if ct >= 0 else -1)
        y = cy + r * (abs(st) ** (2 / n)) * (1 if st >= 0 else -1)
        pts.append(f"{x:.2f},{y:.2f}")
    return "M " + " L ".join(pts) + " Z"


SQ_256 = squircle_path(128, 128, 110, n=4.7, steps=128)
SQ_INNER_256 = squircle_path(128, 128, 108, n=4.7, steps=128)
SQ_MASK_256 = squircle_path(128, 128, 106, n=4.7, steps=128)

# Helpers for detailed reference-matched glyphs
def clock_ticks_svg():
    lines = []
    for i in range(60):
        ang = math.radians(i * 6 - 90)
        is_hr = (i % 5 == 0)
        r1 = 18.8 if is_hr else 19.8
        r2 = 22.8
        x1, y1 = 32 + r1 * math.cos(ang), 32 + r1 * math.sin(ang)
        x2, y2 = 32 + r2 * math.cos(ang), 32 + r2 * math.sin(ang)
        sw = 1.45 if is_hr else 0.7
        op = "0.92" if is_hr else "0.48"
        lines.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="#fff" stroke-width="{sw}" stroke-linecap="round" opacity="{op}"/>')
    return "".join(lines)

def photos_petals_svg():
    petals = []
    for i in range(8):
        ang = i * 45
        op = "0.90" if i % 2 == 0 else "0.52"
        petals.append(f'<ellipse cx="32" cy="19.5" rx="5.8" ry="10.8" fill="url(#g3d)" opacity="{op}" transform="rotate({ang} 32 32)"/>')
    return "".join(petals)

CLOCK_TICKS = clock_ticks_svg()
PHOTOS_PETALS = photos_petals_svg()

# (name, label, base_svg, knockout_svg) — pure white-to-silver 3D sculpted glyphs (ZERO color!)
# {{W}} = url(#g3d) (glossy white -> frosted silver vertical gradient)
# {{M}} = url(#gMid) (softer frosted silver glass layer)
# {{S}} = rgba(255,255,255,0.22) (subtle smoky translucent glass layer)
ICONS = [
    ("phone", "Phone",
     '<path d="M18.8 13.4c1.3-.7 2.9-.5 4 .5l5.1 4.8c1.2 1.1 1.4 3 .5 4.3l-2.3 3.4c-.5.7-.5 1.6 0 2.3 2.3 3.2 5.4 6.3 8.6 8.6.7.5 1.6.5 2.3 0l3.4-2.3c1.3-.9 3.2-.7 4.3.5l4.8 5.1c1 1.1 1.2 2.7.5 4-2 3.8-6.2 6-10.5 5.3-8.1-1.3-16-6.2-21.5-11.7S12.6 25.2 11.3 17.1c-.7-4.3 1.5-8.5 5.3-10.5z" fill="{{W}}" transform="translate(3,3) scale(0.92)"/>',
     ''),
    ("messages", "Messages",
     '<path d="M32 12C19.6 12 9.5 20.1 9.5 30.2c0 5.4 2.9 10.2 7.5 13.5-.3 3.2-1.8 6.3-3.5 8.1 4.3-.4 8.2-1.9 11-3.8 2.4.6 4.9.9 7.5.9 12.4 0 22.5-8.1 22.5-18.2S44.4 12 32 12z" fill="{{W}}"/>',
     ''),
    ("contacts", "Contacts",
     '<circle cx="32" cy="22.5" r="10" fill="{{W}}"/><path d="M13 50.5c0-9 8.5-15.2 19-15.2s19 6.2 19 15.2c0 2-1.6 3.5-3.6 3.5H16.6c-2 0-3.6-1.5-3.6-3.5z" fill="{{W}}"/>',
     ''),
    ("camera", "Camera",
     '<circle cx="32" cy="32" r="21" fill="none" stroke="{{W}}" stroke-width="2.6" opacity="0.9"/><circle cx="32" cy="32" r="17" fill="{{S}}" stroke="{{M}}" stroke-width="1.2"/><circle cx="32" cy="32" r="11.5" fill="none" stroke="{{W}}" stroke-width="2.8"/><circle cx="28.5" cy="28" r="5" fill="#ffffff" opacity="0.65"/>',
     ''),
    ("gallery", "Gallery",
     '<rect x="10" y="12" width="44" height="40" rx="10" fill="{{W}}"/>',
     '<circle cx="23.5" cy="25" r="5" fill="#000"/><path d="M13 44.5L26 30.5l8.5 8.5L42.5 31 51 44.5c0 2.5-2 4.5-4.5 4.5h-29c-2.5 0-4.5-2-4.5-4.5z" fill="#000"/>'),
    ("photos", "Photos",
     PHOTOS_PETALS,
     ''),
    ("clock", "Clock",
     f'{CLOCK_TICKS}<line x1="32" y1="32" x2="21.5" y2="26.5" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/><line x1="32" y1="32" x2="45.5" y2="38.5" stroke="#fff" stroke-width="1.9" stroke-linecap="round"/><circle cx="32" cy="32" r="2.2" fill="#fff"/>',
     ''),
    ("calculator", "Calculator",
     '<rect x="11" y="11" width="42" height="42" rx="11" fill="{{W}}"/>',
     '<path d="M22.5 18.5v10M17.5 23.5h10M37 23.5h9.5M19 39.5l7.5 7.5M26.5 39.5L19 47M37 40.5h9.5M37 46h9.5" stroke="#000" stroke-width="4" stroke-linecap="round"/>'),
    ("calendar", "Calendar",
     '<text x="32" y="23.5" text-anchor="middle" font-family="Inter,system-ui,sans-serif" font-size="11.5" font-weight="600" fill="{{M}}" letter-spacing="0.4">WED</text><text x="32" y="50" text-anchor="middle" font-family="Inter,system-ui,sans-serif" font-size="28" font-weight="500" fill="{{W}}">30</text>',
     ''),
    ("settings", "Settings",
     '<path d="M29 9.5h6l1.3 4.8c1.2.3 2.3.8 3.3 1.4l4.5-2.3 4.2 4.2-2.3 4.5c.6 1 1.1 2.1 1.4 3.3L52.5 26.8v6l-4.8 1.3c-.3 1.2-.8 2.3-1.4 3.3l2.3 4.5-4.2 4.2-4.5-2.3c-1 .6-2.1 1.1-3.3 1.4L35.2 50h-6l-1.3-4.8c-1.2-.3-2.3-.8-3.3-1.4l-4.5 2.3-4.2-4.2 2.3-4.5c-.6-1-1.1-2.1-1.4-3.3L12 32.8v-6l4.8-1.3c.3-1.2.8-2.3 1.4-3.3l-2.3-4.5 4.2-4.2 4.5 2.3c1-.6 2.1-1.1 3.3-1.4L29 9.5z" transform="translate(0,2.2)" fill="none" stroke="{{W}}" stroke-width="2.6" stroke-linejoin="round"/><circle cx="32" cy="32" r="11.8" fill="none" stroke="{{W}}" stroke-width="2.6"/><circle cx="32" cy="32" r="5" fill="{{W}}"/><path d="M32 20.2v6.8M22 37.8l5.8-3.4M42 37.8l-5.8-3.4" stroke="{{W}}" stroke-width="2.4" stroke-linecap="round"/>',
     ''),
    ("files", "Files",
     '<path d="M9 20a6.5 6.5 0 0 1 6.5-6.5h11l4.5 5H48.5a6.5 6.5 0 0 1 6.5 6.5v20.5a6.5 6.5 0 0 1-6.5 6.5h-33A6.5 6.5 0 0 1 9 45.5V20z" fill="{{S}}" stroke="{{W}}" stroke-width="1.6"/><rect x="9" y="23.5" width="46" height="28.5" rx="6.5" fill="{{W}}"/>',
     '<line x1="9" y1="29.5" x2="55" y2="29.5" stroke="#000" stroke-width="1.2" opacity="0.22"/>'),
    ("weather", "Weather",
     '<circle cx="41.5" cy="22.5" r="10.8" fill="{{M}}"/><path d="M18.5 47h26a10.2 10.2 0 0 0 1.4-20.3A13.8 13.8 0 0 0 19.2 24.5a11.3 11.3 0 0 0-.7 22.5z" fill="{{W}}"/>',
     ''),
    ("notes", "Notes",
     '<rect x="7" y="7" width="50" height="15" rx="6" fill="{{W}}"/><path d="M10 28h44M10 39h44M10 50h44" stroke="rgba(255,255,255,0.42)" stroke-width="1.5" stroke-linecap="round"/><path d="M10 24.5h44" stroke="rgba(255,255,255,0.68)" stroke-width="1.4" stroke-dasharray="1.8 3.2" stroke-linecap="round"/>',
     ''),
    ("music", "Music",
     '<path d="M24 41.5V19c0-1.5 1-2.8 2.5-3.1l18.5-3.9c2-.4 3.8 1.1 3.8 3.1v22.6" fill="none" stroke="{{W}}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/><ellipse cx="19.2" cy="44" rx="7" ry="5.8" fill="{{W}}"/><ellipse cx="44" cy="40" rx="7" ry="5.8" fill="{{W}}"/>',
     ''),
    ("recorder", "Recorder",
     '<rect x="23.5" y="10" width="17" height="27.5" rx="8.5" fill="{{W}}"/><path d="M16 31c0 8.8 7.2 16 16 16s16-7.2 16-16M32 47v7.5M22.5 54.5h19" fill="none" stroke="{{W}}" stroke-width="4.4" stroke-linecap="round"/>',
     ''),
    ("compass", "Compass",
     '<circle cx="32" cy="32" r="21.5" fill="none" stroke="{{W}}" stroke-width="2.2" opacity="0.88"/><polygon points="32,12.5 39,32 25,32" fill="{{W}}"/><polygon points="32,51.5 39,32 25,32" fill="{{M}}"/>',
     '<circle cx="32" cy="32" r="2.6" fill="#000"/>'),
    ("chrome", "Chrome",
     '<circle cx="32" cy="32" r="20.5" fill="none" stroke="{{W}}" stroke-width="8.5" stroke-dasharray="40.5 2.4 40.5 2.4 40.5 2.4"/><circle cx="32" cy="32" r="8.8" fill="{{W}}"/>',
     ''),
    ("gmail", "Gmail",
     '<rect x="8.5" y="15.5" width="47" height="33" rx="6" fill="{{W}}"/>',
     '<path d="M8.5 18.5L32 35.5 55.5 18.5" fill="none" stroke="#000" stroke-width="2.6" stroke-linejoin="round"/><path d="M11 46.5L24.5 33.5M53 46.5L39.5 33.5" stroke="#000" stroke-width="1.8" opacity="0.45"/>'),
    ("maps", "Maps",
     '<path d="M6 20h52M6 42h52M21 6v52M43 6v52" stroke="rgba(255,255,255,0.22)" stroke-width="4"/><circle cx="32" cy="32" r="15.5" fill="{{W}}"/><path d="M32 21l7.2 18.5-7.2-4.2-7.2 4.2z" fill="rgba(0,0,0,0.0)"/>',
     '<path d="M32 20.5l7.4 18.5-7.4-4.2-7.4 4.2z" fill="#000"/>'),
    ("drive", "Drive",
     '<path d="M25.5 12h13L53.5 38h-13L25.5 12z" fill="{{W}}"/><path d="M10.5 38L24.5 13.5 31.2 25.5 17.2 50 10.5 38z" fill="{{M}}"/><path d="M17.2 50l6.8-12h29.5L46.8 50H17.2z" fill="{{W}}" opacity="0.88"/>',
     ''),
    ("youtube", "YouTube",
     '<rect x="7" y="14.5" width="50" height="35" rx="11.5" fill="{{W}}"/>',
     '<polygon points="26.5,23.5 26.5,40.5 41.5,32" fill="#000"/>'),
    ("yt_music", "YT Music",
     '<circle cx="32" cy="32" r="22" fill="{{W}}"/>',
     '<circle cx="32" cy="32" r="13.2" fill="none" stroke="#000" stroke-width="2.6"/><polygon points="28.2,26 28.2,38 39,32" fill="#000"/>'),
    ("play_store", "Play Store",
     '<path d="M15.5 11.5c-.8.8-1.2 1.9-1.2 3.3v34.4c0 1.4.4 2.5 1.2 3.3L35.2 32 15.5 11.5z" fill="{{W}}"/><path d="M35.2 32l9-9L19.4 9c-1.5-.8-2.9-.5-3.9.6L35.2 32z" fill="{{M}}"/><path d="M35.2 32L15.5 52.5c1 1.1 2.4 1.4 3.9.6l24.8-14-9-7.1z" fill="{{M}}"/><path d="M44.2 23l-9 9 9 9 7.2-4c2.3-1.3 2.3-4.5 0-5.8l-7.2-4z" fill="{{W}}"/>',
     ''),
    ("google_pay", "Google Pay",
     '<path d="M15.5 33c0-9.6 7.9-17.5 17.5-17.5h4.8c4.8 0 8.7 3.9 8.7 8.7s-3.9 8.8-8.7 8.8H24" fill="none" stroke="{{W}}" stroke-width="6.8" stroke-linecap="round"/><path d="M48.5 31c0 9.6-7.9 17.5-17.5 17.5h-4.8c-4.8 0-8.7-3.9-8.7-8.7" fill="none" stroke="{{M}}" stroke-width="6.8" stroke-linecap="round"/><circle cx="44.5" cy="24" r="4.6" fill="{{W}}"/><circle cx="19.5" cy="40" r="4.6" fill="{{W}}"/>',
     ''),
    ("whatsapp", "WhatsApp",
     '<path d="M32 10c-12 0-21.8 9.4-21.8 21 0 4.1 1.2 7.9 3.3 11L10.8 53l11.5-3c3 1.4 6.3 2.1 9.7 2.1 12 0 21.8-9.4 21.8-21S44 10 32 10z" fill="{{W}}"/>',
     '<path d="M23.8 22.5c-.5 0-1.5.2-2.2 1-1.7 1.8-2.3 4.8-.2 8.6 2.5 4.6 6.9 8.4 11.7 9.9 3.7 1.2 6.2.2 7.1-.9.7-.9.9-2.3.7-2.8-.2-.3-.8-.5-1.8-1l-4-2c-.6-.3-1.2-.1-1.6.4l-1.3 1.8c-.3.4-.8.5-1.4.2-2.9-1.4-5.4-3.6-7-6.3-.3-.5-.2-1 .2-1.5l1.3-1.4c.4-.4.5-1 .2-1.7l-1.8-4c-.4-.9-.9-1.3-1.7-1.3h-.4z" fill="#000"/>'),
    ("telegram", "Telegram",
     '<circle cx="32" cy="32" r="22" fill="{{W}}"/>',
     '<path d="M45 20L17 31c-1.2.4-1.1 2.1.2 2.4l7 2.1 2.7 8.6c.3 1 1.7 1.3 2.4.4l4-4.4 7.3 5.4c1 .7 2.5.2 2.7-1l4.2-22.2c.3-1.6-1.1-2.8-2.5-2.3z" fill="#000"/>'),
    ("instagram", "Instagram",
     '<rect x="11" y="11" width="42" height="42" rx="12.5" fill="none" stroke="{{W}}" stroke-width="5"/><circle cx="32" cy="32" r="10.2" fill="none" stroke="{{W}}" stroke-width="5"/><circle cx="44.2" cy="19.8" r="3.1" fill="{{W}}"/>',
     ''),
    ("twitter_x", "X",
     '<path d="M15 13h10.5l7.8 11.7L43.5 13h5.7L36.5 29.6 51 51H40.5l-8.8-13.2L20.6 51H15l13.9-17L15 13zm5.4 3.4l21 31.2h3.4L23.8 16.4h-3.4z" fill="{{W}}"/>',
     ''),
    ("reddit", "Reddit",
     '<path d="M35 19.5l2.2-6.8 6.8 1.6" fill="none" stroke="{{W}}" stroke-width="2.6" stroke-linecap="round"/><circle cx="45.2" cy="14.5" r="3.2" fill="{{W}}"/><circle cx="17.5" cy="32.5" r="5" fill="{{W}}"/><circle cx="46.5" cy="32.5" r="5" fill="{{W}}"/><ellipse cx="32" cy="35" rx="16.5" ry="12.8" fill="{{W}}"/>',
     '<circle cx="26" cy="33.2" r="2.8" fill="#000"/><circle cx="38" cy="33.2" r="2.8" fill="#000"/><path d="M25.8 40.5c3.4 2.8 9 2.8 12.4 0" fill="none" stroke="#000" stroke-width="2.5" stroke-linecap="round"/>'),
    ("discord", "Discord",
     '<path d="M22.2 16.5c-4.7 1-8.9 3.7-8.9 3.7-3.4 6.2-4.7 14-4 21.8 4 3 8.4 4.6 12.4 5.2l2.4-3.6c-2.2-.8-4-1.9-5.3-3.1.7.5 2.6 1.5 4.4 2.1 5.6 2 12.4 2 18 0 1.8-.6 3.7-1.6 4.4-2.1-1.3 1.2-3.1 2.3-5.3 3.1l2.4 3.6c4-.6 8.4-2.2 12.4-5.2.7-7.8-.6-15.6-4-21.8 0 0-4.2-2.7-8.9-3.7l-1.6 3.1c-5.2-.8-11.4-.8-16.6 0l-1.6-3.1z" fill="{{W}}"/>',
     '<circle cx="24.5" cy="32.5" r="3.8" fill="#000"/><circle cx="39.5" cy="32.5" r="3.8" fill="#000"/>'),
    ("linkedin", "LinkedIn",
     '<rect x="11" y="11" width="42" height="42" rx="10.5" fill="{{W}}"/>',
     '<rect x="18.8" y="26.5" width="5.5" height="17.8" rx="1.6" fill="#000"/><circle cx="21.5" cy="20.2" r="3.3" fill="#000"/><path d="M29 26.5h5.2v2.5c1.3-1.9 3.3-3 6-3 4.4 0 7.2 2.8 7.2 8v10.3H42v-9.2c0-2.6-1-4.1-3.3-4.1-2.5 0-4.2 1.7-4.2 4.3v9H29V26.5z" fill="#000"/>'),
    ("snapchat", "Snapchat",
     '<path d="M32 10c-7.8 0-13.5 5.7-13.5 13.8v5c-.9.4-2.4.2-3.4.7-.9.6-.7 1.9.3 2.5 1.2.6 2.5 1 2.7 2.1-1 5.3-5 9.6-9.7 11.7-1 .4-1.2 1.9-.2 2.5 2.6 1.5 6.2 2.1 8.1 3.5 1 .7 2.4 2.2 4.6 2.2 3.1 0 5.4-1.8 11.1-1.8s8 1.8 11.1 1.8c2.2 0 3.6-1.5 4.6-2.2 1.9-1.4 5.5-2 8.1-3.5 1-.6.8-2.1-.2-2.5-4.7-2.1-8.7-6.4-9.7-11.7.2-1.1 1.5-1.5 2.7-2.1 1-.6 1.2-1.9.3-2.5-1-.5-2.5-.3-3.4-.7v-5C45.5 15.7 39.8 10 32 10z" fill="{{W}}"/>',
     ''),
    ("spotify", "Spotify",
     '<circle cx="32" cy="32" r="22" fill="{{W}}"/>',
     '<path d="M19 25c8.8-2.5 19-2 26.8 2.2M20.8 33c7.3-2.1 16-1.6 22.4 2M22.8 40.5c6-1.6 12.6-1.2 17.8 1.7" fill="none" stroke="#000" stroke-width="4.2" stroke-linecap="round"/>'),
    ("netflix", "Netflix",
     '<path d="M18 10h7.6v44H18V10zM38.4 10H46v44h-7.6V10z" fill="{{M}}"/><path d="M18 10h8l20 44h-8L18 10z" fill="{{W}}"/>',
     ''),
    ("prime_video", "Prime Video",
     '<polygon points="24,16 24,38 43,27" fill="{{W}}"/><path d="M14 45c10 7.2 26 7.2 36 0" fill="none" stroke="{{W}}" stroke-width="4.4" stroke-linecap="round"/><path d="M45 42.2l6.2 2.2-2.4 5.5" fill="none" stroke="{{W}}" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round"/>',
     ''),
    ("github", "GitHub",
     '<path d="M32 10c-12.2 0-22 9.8-22 22 0 9.7 6.3 18 15 21 1.1.2 1.5-.5 1.5-1.1v-3.8c-6.1 1.3-7.4-2.9-7.4-2.9-1-2.5-2.4-3.2-2.4-3.2-2-1.3.1-1.3.1-1.3 2.2.1 3.3 2.2 3.3 2.2 1.9 3.3 5.1 2.3 6.3 1.8.2-1.4.7-2.3 1.4-2.9-4.9-.5-10-2.4-10-10.8 0-2.4.9-4.3 2.2-5.9-.2-.5-.9-2.8.2-5.8 0 0 1.8-.6 6 2.2 1.8-.5 3.6-.7 5.5-.7s3.8.2 5.5.7c4.2-2.8 6-2.2 6-2.2 1.2 3 .4 5.3.2 5.8 1.4 1.6 2.2 3.5 2.2 5.9 0 8.4-5.1 10.3-10 10.8.8.7 1.5 2 1.5 4.1v6.1c0 .6.4 1.3 1.5 1.1C47.7 50 54 41.7 54 32c0-12.2-9.8-22-22-22z" fill="{{W}}"/>',
     ''),
    ("amazon", "Amazon",
     '<text x="32" y="34" text-anchor="middle" font-family="Inter,system-ui,sans-serif" font-size="31" font-weight="900" fill="{{W}}">a</text><path d="M15 43c9.8 7.2 24.2 7.2 34 0" fill="none" stroke="{{W}}" stroke-width="4.4" stroke-linecap="round"/><path d="M43.5 40.5l6.5 2.2-2.4 6" fill="none" stroke="{{W}}" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round"/>',
     ''),
    ("phonepe", "PhonePe",
     '<circle cx="32" cy="32" r="22" fill="{{W}}"/>',
     '<text x="32" y="42.8" text-anchor="middle" font-family="Noto Sans Devanagari,Inter,sans-serif" font-size="29" font-weight="800" fill="#000">पे</text>'),
    ("paytm", "Paytm",
     '<rect x="9" y="17" width="46" height="30" rx="8" fill="{{W}}"/>',
     '<path d="M9 26h46" stroke="#000" stroke-width="4.6"/><rect x="16" y="34.5" width="17" height="4.8" rx="2.4" fill="#000"/><circle cx="45" cy="37" r="3.6" fill="#000"/>'),
    ("uber", "Uber",
     '<rect x="12" y="12" width="40" height="40" rx="11" fill="{{W}}"/>',
     '<text x="32" y="41" text-anchor="middle" font-family="Inter,system-ui,sans-serif" font-size="26" font-weight="800" fill="#000">U</text>'),
    ("swiggy", "Swiggy",
     '<path d="M32 9c-10.3 0-18 8-18 18.2 0 12 18 29.2 18 29.2s18-17.2 18-29.2C50 17 42.3 9 32 9z" fill="{{W}}"/>',
     '<path d="M23.5 26.8h17l-2.7 5.8H26.5l8 1.6L32 41.5" fill="none" stroke="#000" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'),
    ("zomato", "Zomato",
     '<rect x="11" y="11" width="42" height="42" rx="12.5" fill="{{W}}"/>',
     '<text x="32" y="40.5" text-anchor="middle" font-family="Inter,system-ui,sans-serif" font-size="25" font-weight="900" font-style="italic" fill="#000">z</text>'),
    ("wallet", "Wallet",
     '<rect x="12" y="15" width="40" height="12" rx="4" fill="{{S}}"/><rect x="11" y="20" width="42" height="12" rx="4" fill="{{M}}"/><rect x="9" y="25" width="46" height="25" rx="7.5" fill="{{W}}"/>',
     '<rect x="38" y="33.5" width="13" height="8" rx="3" fill="#000"/>'),
    ("torch", "Flashlight",
     '<path d="M21 12h22l-4.5 11.5h-13L21 12z" fill="{{M}}"/><rect x="23.5" y="23.5" width="17" height="8.5" rx="2" fill="{{W}}"/><rect x="26.5" y="32" width="11" height="22" rx="4.5" fill="{{W}}"/>',
     '<circle cx="32" cy="40.5" r="2.6" fill="#000"/>'),
    # === Added for v4.0.0 from user's ColorOS screenshots ===
    ("google_docs", "Docs",
     '<path d="M16 9h22l10 10v34a4 4 0 0 1-4 4H16a4 4 0 0 1-4-4V13a4 4 0 0 1 4-4z" fill="{{W}}"/><path d="M38 9l10 10H38V9z" fill="{{M}}"/>',
     '<path d="M20 29h24M20 37h24M20 45h16" stroke="#000" stroke-width="3.2" stroke-linecap="round"/>'),
    ("edge", "Edge",
     '<path d="M51 35c0-11.5-8.5-21-19.5-21S12 22.8 12 33.8c0 9.4 6.6 17.2 15.8 18.8-3.8-2.6-6-6.9-5.8-11.8.3-6.6 5.8-11.8 12.4-11.8 5.2 0 9.6 3.2 11.4 7.8.8 2 1.2 4.1 1.2 6.2 2.5-2.1 4-5 4-8z" fill="{{W}}"/><path d="M32 52c8.6 0 15.8-5.4 18.6-13-2.6 2.8-6.4 4.5-10.6 4.5-8.1 0-14.6-6.1-14.6-13.6 0-2.6.8-5 2.1-7-7.2 1.9-12.5 8.2-12.5 15.8 0 7.4 7.6 13.3 17 13.3z" fill="{{M}}"/>',
     ''),
    ("google_search", "Google",
     '<path d="M52 32.5c0-1.4-.1-2.8-.4-4.1H32v7.8h11.3c-.5 2.6-2 4.8-4.2 6.3v5.2h6.8c4-3.7 6.1-9.1 6.1-15.2z" fill="{{W}}"/><path d="M32 53c5.6 0 10.3-1.9 13.8-5.3l-6.8-5.2c-1.9 1.3-4.3 2-7 2-5.4 0-9.9-3.6-11.5-8.5h-7v5.4C17 48.3 24 53 32 53z" fill="{{M}}"/><path d="M20.5 36c-.4-1.3-.7-2.6-.7-4s.2-2.7.7-4v-5.4h-7C11.9 25.4 11 28.6 11 32s.9 6.6 2.5 9.4l7-5.4z" fill="{{W}}"/><path d="M32 19.5c3 0 5.8 1.1 7.9 3.1l5.9-5.9C42.2 13.3 37.5 11 32 11c-8 0-15 4.7-18.5 11.6l7 5.4c1.6-4.9 6.1-8.5 11.5-8.5z" fill="{{W}}"/>',
     ''),
    ("gemini", "Gemini",
     '<path d="M32 8c1.2 12.6 11.4 22.8 24 24-12.6 1.2-22.8 11.4-24 24-1.2-12.6-11.4-22.8-24-24 12.6-1.2 22.8-11.4 24-24z" fill="{{W}}"/>',
     ''),
    ("chatgpt", "ChatGPT",
     '<path d="M32 12c4.4 0 8.2 2.8 9.6 6.8 4.2-.2 8.2 2.1 10.1 6 2.1 4.2 1.2 9.1-2 12.3.4 4.2-1.8 8.4-5.7 10.4-4 2-8.8 1.3-12-1.6-4 1.6-8.7.6-11.5-2.7-2.8-3.4-3.3-8.1-1.3-12-2.9-3.1-3.6-7.8-1.6-11.7 2-3.9 6.2-6.1 10.5-5.5C29.4 12.7 30.7 12 32 12z" fill="none" stroke="{{W}}" stroke-width="3.6"/><circle cx="32" cy="32" r="8.5" fill="none" stroke="{{W}}" stroke-width="3.2"/><path d="M24 25l8-4 8 4v9l-8 4-8-4z" fill="none" stroke="{{W}}" stroke-width="2.6" stroke-linejoin="round"/>',
     ''),
    ("google_news", "News",
     '<rect x="11" y="13" width="42" height="38" rx="6" fill="{{M}}"/><rect x="15" y="18" width="34" height="30" rx="4" fill="{{W}}"/>',
     '<rect x="20" y="23" width="12" height="10" rx="1.8" fill="#000"/><path d="M35 24.5h10M35 30.5h10M20 38.5h25M20 43.5h18" stroke="#000" stroke-width="2.8" stroke-linecap="round"/>'),
    ("finshots", "Finshots",
     '<path d="M15 16h34l-3 10H18l-3-10z" fill="{{W}}"/><path d="M18 28h28l-2 22a4 4 0 0 1-4 4H24a4 4 0 0 1-4-4l-2-22z" fill="{{W}}"/>',
     '<path d="M24 35h16M24 41.5h10M34 35v12" stroke="#000" stroke-width="3.2" stroke-linecap="round"/>'),
    ("adda247", "Adda247",
     '<path d="M32 11L13 51h9.5l4-9h11l4 9H51L32 11z" fill="{{W}}"/>',
     '<polygon points="32,23 28.2,34.5 35.8,34.5" fill="#000"/>'),
    ("practicemock", "PracticeMock",
     '<circle cx="32" cy="32" r="21" fill="{{W}}"/>',
     '<path d="M25 46V21h9a7.5 7.5 0 0 1 0 15h-9" fill="none" stroke="#000" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>'),
    ("freejobalert", "FreeJobAlert",
     '<path d="M38 11v27.5C38 46.5 31.5 53 23.5 53S9 46.5 9 38.5h8.2c0 3.5 2.8 6.3 6.3 6.3s6.3-2.8 6.3-6.3V11H38z" transform="translate(8,0)" fill="{{W}}"/>',
     ''),
    ("english_dict", "English Dict",
     '<rect x="14" y="10" width="36" height="44" rx="5" fill="{{W}}"/>',
     '<path d="M22 10v44" stroke="#000" stroke-width="2.4"/><rect x="29" y="25" width="12" height="12" rx="2" fill="none" stroke="#000" stroke-width="2.6"/><circle cx="35" cy="31" r="2" fill="#000"/>'),
    ("etbfsi", "ETBFSI",
     '<rect x="10" y="12" width="44" height="40" rx="8" fill="{{W}}"/>',
     '<text x="32" y="31" text-anchor="middle" font-family="Georgia,serif" font-size="16" font-weight="800" fill="#000">ET</text><text x="32" y="45" text-anchor="middle" font-family="Inter,sans-serif" font-size="10.5" font-weight="800" fill="#000">BFSI</text>'),
    ("realme_link", "realme Link",
     '<circle cx="32" cy="32" r="19" fill="none" stroke="{{W}}" stroke-width="5.5"/><path d="M24 14v18a8 8 0 0 0 16 0" fill="none" stroke="{{W}}" stroke-width="5.5" stroke-linecap="round"/><circle cx="40" cy="32" r="3.5" fill="{{W}}"/>',
     ''),
    ("jiohome", "JioHome",
     '<path d="M32 11L11 28.5V50a4 4 0 0 0 4 4h34a4 4 0 0 0 4-4V28.5L32 11z" fill="{{W}}"/>',
     '<circle cx="32" cy="28" r="2.8" fill="#000"/><circle cx="24" cy="36" r="2.8" fill="#000"/><circle cx="40" cy="36" r="2.8" fill="#000"/><circle cx="27.5" cy="44" r="2.6" fill="#000"/><circle cx="36.5" cy="44" r="2.6" fill="#000"/>'),
    ("ntes", "NTES",
     '<rect x="12" y="10" width="40" height="44" rx="7" fill="{{W}}"/>',
     '<path d="M20 20h24v16H20z" fill="#000" opacity="0.18"/><rect x="23" y="19" width="18" height="14" rx="3" fill="#000"/><circle cx="26" cy="40" r="2.4" fill="#000"/><circle cx="38" cy="40" r="2.4" fill="#000"/><path d="M22 48l5-4M42 48l-5-4" stroke="#000" stroke-width="2.6" stroke-linecap="round"/>'),
    ("railone", "RailOne",
     '<path d="M12 36c6-12 20-16 40-16l-6 10H28c-6 0-12 2-16 6z" fill="{{W}}"/><path d="M14 41h36" stroke="{{W}}" stroke-width="3.2" stroke-linecap="round"/><path d="M18 47h26" stroke="{{M}}" stroke-width="2.8" stroke-linecap="round"/>',
     ''),
    ("where_is_my_train", "Where is My Train",
     '<path d="M32 9c-10.5 0-19 8.3-19 18.5C13 40.5 32 55 32 55s19-14.5 19-27.5C51 17.3 42.5 9 32 9z" fill="{{W}}"/>',
     '<rect x="23" y="18" width="18" height="17" rx="4" fill="#000"/><rect x="26" y="21" width="12" height="6" rx="1.5" fill="#fff"/><circle cx="27" cy="31" r="1.6" fill="#fff"/><circle cx="37" cy="31" r="1.6" fill="#fff"/>'),
    ("rapido", "Rapido",
     '<rect x="11" y="11" width="42" height="42" rx="12" fill="{{W}}"/>',
     '<text x="32" y="38.5" text-anchor="middle" font-family="Inter,system-ui,sans-serif" font-size="11.5" font-weight="900" fill="#000">rapido</text>'),
    ("railradar", "RailRadar",
     '<circle cx="32" cy="32" r="21" fill="none" stroke="{{M}}" stroke-width="2.6"/><circle cx="32" cy="32" r="14" fill="none" stroke="{{M}}" stroke-width="2.4"/><path d="M17 39c8-6 18-11 30-13l-6 11c-8 1-16 2-24 2z" fill="{{W}}"/>',
     ''),
    ("railvista", "RailVista",
     '<rect x="10" y="13" width="44" height="38" rx="9" fill="{{W}}"/>',
     '<path d="M22 23l10 19 10-19" fill="none" stroke="#000" stroke-width="4.4" stroke-linecap="round" stroke-linejoin="round"/><path d="M18 44h28" stroke="#000" stroke-width="2.2" stroke-linecap="round"/>'),
    ("thoughts", "Thoughts",
     '<rect x="12" y="12" width="40" height="40" rx="8" fill="none" stroke="{{W}}" stroke-width="3.2"/><path d="M22 25c0-4 3-6 6-6v6h-2v6h-4v-6zm14 0c0-4 3-6 6-6v6h-2v6h-4v-6z" fill="{{W}}"/><path d="M20 40h24" stroke="{{M}}" stroke-width="3" stroke-linecap="round"/>',
     ''),
    ("quotes_app", "Quotes.app",
     '<rect x="12" y="12" width="40" height="40" rx="12" fill="none" stroke="{{W}}" stroke-width="4"/><circle cx="32" cy="31" r="11.5" fill="none" stroke="{{W}}" stroke-width="4"/><path d="M35 34l9 9" stroke="{{W}}" stroke-width="4.2" stroke-linecap="round"/>',
     ''),
    ("good_air", "Good Air",
     '<path d="M47 16C30 16 16 26 16 44c18 0 31-11 31-28z" fill="{{W}}"/>',
     '<path d="M19 43c8-8 16-14 23-20" stroke="#000" stroke-width="3" stroke-linecap="round"/>'),
    ("skipii", "Skipii",
     '<rect x="10" y="17" width="44" height="30" rx="9" fill="{{W}}"/>',
     '<polygon points="21,25 21,39 32,32" fill="#000"/><polygon points="32,25 32,39 43,32" fill="#000"/>'),
    ("nuvio", "Nuvio",
     '<polygon points="18,12 18,52 52,32" fill="{{M}}"/><polygon points="20,16 20,48 47,32" fill="{{W}}"/>',
     '<polygon points="27,25 27,39 39,32" fill="#000"/>'),
    ("bitchord", "BitChord",
     '<circle cx="32" cy="32" r="21" fill="none" stroke="{{M}}" stroke-width="3"/><path d="M19 25c9-2.8 18-2.8 26 0M17.5 33c10-3 20-3 29 0M20 41c8-2.4 16-2.4 24 0" fill="none" stroke="{{W}}" stroke-width="4" stroke-linecap="round"/>',
     ''),
]


def build_icon_svg(icon_def, mode="day"):
    """Exact match to Apple iOS 26 Clear Liquid Glass Light & Dark screenshots."""
    name, label, base_glyph, knockout = icon_def
    is_dark = mode == "night"

    base_rendered = (
        base_glyph.replace("{{W}}", "url(#g3d)")
                  .replace("{{M}}", "url(#gMid)")
                  .replace("{{S}}", "rgba(255,255,255,0.22)")
    )

    if is_dark:
        # Deep smoked obsidian clear glass (exact match to Screenshot 2)
        body_top = "rgba(32, 32, 36, 0.44)"
        body_mid = "rgba(8, 8, 10, 0.56)"
        body_bot = "rgba(18, 18, 22, 0.50)"
        rim_tl = "rgba(255, 255, 255, 0.80)"
        rim_mid = "rgba(255, 255, 255, 0.10)"
        rim_br = "rgba(255, 255, 255, 0.48)"
        g_top, g_mid, g_bot = "#ffffff", "#e2e4e8", "#b4b8c2"
        glyph_shadow = "drop-shadow(0 3px 10px rgba(0,0,0,0.45))"
        outer_shadow = "drop-shadow(0 8px 16px rgba(0,0,0,0.38))"
    else:
        # Ultra-transparent clear crystal glass (exact match to Screenshot 1)
        body_top = "rgba(255, 255, 255, 0.16)"
        body_mid = "rgba(255, 255, 255, 0.04)"
        body_bot = "rgba(255, 255, 255, 0.11)"
        rim_tl = "rgba(255, 255, 255, 0.94)"
        rim_mid = "rgba(255, 255, 255, 0.14)"
        rim_br = "rgba(255, 255, 255, 0.72)"
        g_top, g_mid, g_bot = "#ffffff", "#ededf0", "#d0d2d8"
        glyph_shadow = "drop-shadow(0 2px 6px rgba(0,0,0,0.18))"
        outer_shadow = "drop-shadow(0 6px 14px rgba(0,0,0,0.12))"

    ko_mask_id = f"ko_{name}"
    mask_def = ""
    glyph_wrap_attr = ""
    if knockout:
        mask_def = f'<mask id="{ko_mask_id}"><rect x="0" y="0" width="64" height="64" fill="#fff"/>{knockout}</mask>'
        glyph_wrap_attr = f' mask="url(#{ko_mask_id})"'

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
  <defs>
    <clipPath id="sqClip"><path d="{SQ_256}"/></clipPath>
    {mask_def}
    <linearGradient id="clearBody" x1="0.15" y1="0" x2="0.85" y2="1">
      <stop offset="0%" stop-color="{body_top}"/>
      <stop offset="50%" stop-color="{body_mid}"/>
      <stop offset="100%" stop-color="{body_bot}"/>
    </linearGradient>
    <linearGradient id="fresnelRim" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{rim_tl}"/>
      <stop offset="22%" stop-color="{rim_mid}"/>
      <stop offset="50%" stop-color="rgba(255,255,255,0.03)"/>
      <stop offset="78%" stop-color="{rim_mid}"/>
      <stop offset="100%" stop-color="{rim_br}"/>
    </linearGradient>
    <linearGradient id="g3d" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{g_top}"/>
      <stop offset="55%" stop-color="{g_mid}"/>
      <stop offset="100%" stop-color="{g_bot}"/>
    </linearGradient>
    <linearGradient id="gMid" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="rgba(255,255,255,0.72)"/>
      <stop offset="100%" stop-color="rgba(220,224,230,0.44)"/>
    </linearGradient>
  </defs>

  <g style="filter: {outer_shadow};">
    <!-- Pure transparent glass lens -->
    <path d="{SQ_256}" fill="url(#clearBody)"/>

    <!-- Subtle top sheen ONLY inside squircle, zero bulky ovals -->
    <g clip-path="url(#sqClip)">
      <path d="M 10 10 H 246 V 92 Q 128 52 10 92 Z" fill="rgba(255,255,255,{ '0.07' if is_dark else '0.14' })"/>
      <path d="{SQ_INNER_256}" fill="none" stroke="rgba(255,255,255,{ '0.08' if is_dark else '0.18' })" stroke-width="1"/>
    </g>

    <!-- Sculpted 3D frosted white-to-silver monochrome glyph -->
    <g transform="translate(46,46) scale(2.56)" style="filter: {glyph_shadow};">
      <g{glyph_wrap_attr}>
        {base_rendered}
      </g>
    </g>

    <!-- Surgical razor-thin diagonal Fresnel glass rim (Apple iOS 26 style) -->
    <path d="{SQ_256}" fill="none" stroke="url(#fresnelRim)" stroke-width="2.6"/>
  </g>
</svg>'''


def build_glass_back_svg(mode="day"):
    is_dark = mode == "night"
    t1 = "rgba(32,32,36,0.46)" if is_dark else "rgba(255,255,255,0.16)"
    t2 = "rgba(8,8,10,0.58)" if is_dark else "rgba(255,255,255,0.04)"
    t3 = "rgba(18,18,22,0.52)" if is_dark else "rgba(255,255,255,0.11)"
    rim_tl = "rgba(255,255,255,0.80)" if is_dark else "rgba(255,255,255,0.94)"
    rim_br = "rgba(255,255,255,0.48)" if is_dark else "rgba(255,255,255,0.72)"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
  <defs>
    <linearGradient id="b" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t1}"/><stop offset="50%" stop-color="{t2}"/><stop offset="100%" stop-color="{t3}"/>
    </linearGradient>
    <linearGradient id="r" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{rim_tl}"/><stop offset="22%" stop-color="rgba(255,255,255,0.10)"/>
      <stop offset="78%" stop-color="rgba(255,255,255,0.10)"/><stop offset="100%" stop-color="{rim_br}"/>
    </linearGradient>
  </defs>
  <path d="{SQ_256}" fill="url(#b)"/>
  <path d="{SQ_256}" fill="none" stroke="url(#r)" stroke-width="2.6"/>
</svg>'''


def build_glass_upon_svg(mode="day"):
    is_dark = mode == "night"
    rim_tl = "rgba(255,255,255,0.82)" if is_dark else "rgba(255,255,255,0.95)"
    rim_br = "rgba(255,255,255,0.50)" if is_dark else "rgba(255,255,255,0.74)"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
  <defs>
    <clipPath id="c"><path d="{SQ_256}"/></clipPath>
    <linearGradient id="r" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{rim_tl}"/><stop offset="22%" stop-color="rgba(255,255,255,0.10)"/>
      <stop offset="50%" stop-color="rgba(255,255,255,0.02)"/>
      <stop offset="78%" stop-color="rgba(255,255,255,0.10)"/><stop offset="100%" stop-color="{rim_br}"/>
    </linearGradient>
  </defs>
  <g clip-path="url(#c)">
    <path d="M 10 10 H 246 V 92 Q 128 52 10 92 Z" fill="rgba(255,255,255,{ '0.07' if is_dark else '0.14' })"/>
  </g>
  <path d="{SQ_256}" fill="none" stroke="url(#r)" stroke-width="2.6"/>
</svg>'''


def build_glass_mask_svg():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
  <path fill="#000000" fill-rule="evenodd" d="M 0 0 H 256 V 256 H 0 Z {SQ_MASK_256}"/>
</svg>'''


def build_app_launcher_svg():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#22242a"/><stop offset="100%" stop-color="#090a0d"/>
    </linearGradient>
    <linearGradient id="g3d" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#ffffff"/><stop offset="100%" stop-color="#b8bcc6"/>
    </linearGradient>
    <linearGradient id="r" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="rgba(255,255,255,0.88)"/><stop offset="50%" stop-color="rgba(255,255,255,0.12)"/><stop offset="100%" stop-color="rgba(255,255,255,0.55)"/>
    </linearGradient>
  </defs>
  <path d="{SQ_256}" fill="url(#bg)"/>
  <path d="M128 56 C128 56 78 114 78 152 C78 179.6 100.4 202 128 202 C155.6 202 178 179.6 178 152 C178 114 128 56 128 56 Z" fill="url(#g3d)"/>
  <path d="M104 146 C102 130 112 114 122 102" fill="none" stroke="rgba(0,0,0,0.22)" stroke-width="6" stroke-linecap="round"/>
  <path d="{SQ_256}" fill="none" stroke="url(#r)" stroke-width="3.5"/>
</svg>'''


def render_svg_to_png(page, svg_str, out_path, size=256):
    html = f'<!DOCTYPE html><html><body style="margin:0;padding:0;background:transparent;width:{size}px;height:{size}px;overflow:hidden;">{svg_str}</body></html>'
    page.set_viewport_size({"width": size, "height": size})
    page.set_content(html, wait_until="load")
    page.screenshot(path=str(out_path), omit_background=True, clip={"x": 0, "y": 0, "width": size, "height": size})


def make_contact_sheet(mode, bg_img, out_path, start=0, end=24):
    """Show exact transparency over a rich light/dark wallpaper."""
    wall = Image.open(bg_img).convert("RGBA").resize((1080, 1460), Image.Resampling.LANCZOS)
    cols = 4
    icon_sz = 188
    gap_x = (1080 - cols * icon_sz) // (cols + 1)
    y_start = 90
    row_h = 225
    src_dir = NIGHT_DIR if mode == "night" else DAY_DIR
    for idx, icon_def in enumerate(ICONS[start:end]):
        r, c = divmod(idx, cols)
        im = Image.open(src_dir / f"{icon_def[0]}.png").convert("RGBA").resize((icon_sz, icon_sz), Image.Resampling.LANCZOS)
        wall.alpha_composite(im, (gap_x + c * (icon_sz + gap_x), y_start + r * row_h))
    wall.convert("RGB").save(out_path, quality=92)


def main():
    print(f"Generating v3.0.0 Reference-Matched Clear Liquid Glass ({len(ICONS)} icons x Day/Night)...")
    manifest = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(device_scale_factor=1)
        for idx, icon_def in enumerate(ICONS, 1):
            name, label = icon_def[0], icon_def[1]
            for mode, res_dir, png_dir, svg_dir in [
                ("day", DAY_DIR, PNG_DAY_DIR, SVG_DAY_DIR),
                ("night", NIGHT_DIR, PNG_NIGHT_DIR, SVG_NIGHT_DIR),
            ]:
                svg = build_icon_svg(icon_def, mode=mode)
                (svg_dir / f"{name}.svg").write_text(svg, encoding="utf-8")
                out_png = res_dir / f"{name}.png"
                render_svg_to_png(page, svg, out_png, size=256)
                (png_dir / f"{name}.png").write_bytes(out_png.read_bytes())
            manifest.append({"name": name, "label": label})
            if idx % 11 == 0 or idx == len(ICONS):
                print(f"  Rendered {idx}/{len(ICONS)} pairs")

        for mode, res_dir in [("day", DAY_DIR), ("night", NIGHT_DIR)]:
            render_svg_to_png(page, build_glass_back_svg(mode), res_dir / "glass_back.png", size=256)
            render_svg_to_png(page, build_glass_upon_svg(mode), res_dir / "glass_upon.png", size=256)
            (MASK_EXPORT_DIR / f"glass_back_{mode}.png").write_bytes((res_dir / "glass_back.png").read_bytes())
            (MASK_EXPORT_DIR / f"glass_upon_{mode}.png").write_bytes((res_dir / "glass_upon.png").read_bytes())

        render_svg_to_png(page, build_glass_mask_svg(), DAY_DIR / "glass_mask.png", size=256)
        (MASK_EXPORT_DIR / "glass_mask.png").write_bytes((DAY_DIR / "glass_mask.png").read_bytes())
        render_svg_to_png(page, build_app_launcher_svg(), DAY_DIR / "ic_launcher_art.png", size=256)
        (ROOT / "export" / "ic_launcher.png").write_bytes((DAY_DIR / "ic_launcher_art.png").read_bytes())
        xxxhdpi = RES / "mipmap-xxxhdpi"
        xxxhdpi.mkdir(parents=True, exist_ok=True)
        render_svg_to_png(page, build_app_launcher_svg(), xxxhdpi / "ic_launcher.png", size=192)
        render_svg_to_png(page, build_app_launcher_svg(), xxxhdpi / "ic_launcher_round.png", size=192)
        browser.close()

    # Show Day on muted slate/photo-tone & Night on pure deep dark wallpaper matching reference screenshots!
    make_contact_sheet("day", DAY_DIR / "wall_aurora_day.jpg", PREVIEW_DIR / "sheet_day.jpg", 0, 24)
    make_contact_sheet("day", DAY_DIR / "wall_ocean_day.jpg", PREVIEW_DIR / "sheet_day_2.jpg", 24, 44)
    make_contact_sheet("night", DAY_DIR / "wall_aurora_night.jpg", PREVIEW_DIR / "sheet_night.jpg", 0, 24)
    make_contact_sheet("night", DAY_DIR / "wall_ocean_night.jpg", PREVIEW_DIR / "sheet_night_2.jpg", 24, 44)

    (ROOT / "export" / "icons.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    zip_path = ROOT / "LiquidGlass-Icons-DayNight.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for file in sorted((ROOT / "export").rglob("*")):
            if file.is_file():
                zf.write(file, arcname=file.relative_to(ROOT / "export"))
    print(f"Done! Created {zip_path} ({zip_path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
