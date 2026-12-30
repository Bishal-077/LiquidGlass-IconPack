#!/usr/bin/env python3
"""
Liquid Glass Icon Pack Asset Generator (Day + Night + Universal Mask + Wallpapers)
Renders museum-grade translucent liquid glass squircle icons via headless Chromium.
"""
import json
import math
import os
import zipfile
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw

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


def squircle_path(cx, cy, r, n=4.6, steps=120):
    """Smooth continuous-curve superellipse SVG path (iOS/OneUI glass squircle)."""
    pts = []
    for i in range(steps):
        t = (2 * math.pi * i) / steps
        ct, st = math.cos(t), math.sin(t)
        x = cx + r * (abs(ct) ** (2 / n)) * (1 if ct >= 0 else -1)
        y = cy + r * (abs(st) ** (2 / n)) * (1 if st >= 0 else -1)
        pts.append(f"{x:.2f},{y:.2f}")
    return "M " + " L ".join(pts) + " Z"


SQ_256 = squircle_path(128, 128, 108, n=4.6, steps=128)
SQ_INNER_256 = squircle_path(128, 128, 104.5, n=4.6, steps=128)
SQ_CORE_256 = squircle_path(128, 128, 99, n=4.6, steps=128)
SQ_MASK_256 = squircle_path(128, 128, 104, n=4.6, steps=128)

# Palette: (name, label, accent_day_1, accent_day_2, accent_night_1, accent_night_2, glyph_svg_64)
# glyph_svg uses currentColor or url(#gAccent) or custom multi-color fragments marked with {{A1}}, {{A2}}, {{MODE}}
ICONS = [
    ("phone", "Phone", "#10b981", "#059669", "#5eead4", "#34d399",
     '<path d="M18.8 13.4c1.3-.7 2.9-.5 4 .5l5.1 4.8c1.2 1.1 1.4 3 .5 4.3l-2.3 3.4c-.5.7-.5 1.6 0 2.3 2.3 3.2 5.4 6.3 8.6 8.6.7.5 1.6.5 2.3 0l3.4-2.3c1.3-.9 3.2-.7 4.3.5l4.8 5.1c1 1.1 1.2 2.7.5 4-2 3.8-6.2 6-10.5 5.3-8.1-1.3-16-6.2-21.5-11.7S12.6 25.2 11.3 17.1c-.7-4.3 1.5-8.5 5.3-10.5z" fill="url(#gAccent)" transform="translate(3,3) scale(0.92)"/>'),
    ("messages", "Messages", "#0284c7", "#2563eb", "#7dd3fc", "#60a5fa",
     '<path d="M14 19c0-4.4 3.6-8 8-8h20c4.4 0 8 3.6 8 8v15c0 4.4-3.6 8-8 8H28l-9.5 7.5c-1.1.9-2.7.1-2.7-1.3V42h-1.8c-0 0 0 0 0 0V19z" fill="url(#gAccent)"/><circle cx="24" cy="26.5" r="2.6" fill="#fff" opacity="0.92"/><circle cx="32" cy="26.5" r="2.6" fill="#fff" opacity="0.92"/><circle cx="40" cy="26.5" r="2.6" fill="#fff" opacity="0.92"/>'),
    ("contacts", "Contacts", "#4f46e5", "#7c3aed", "#a5b4fc", "#c4b5fd",
     '<circle cx="32" cy="23" r="9.5" fill="url(#gAccent)"/><path d="M14 49.5c0-8.6 8.1-14.5 18-14.5s18 5.9 18 14.5c0 2-1.6 3.5-3.5 3.5h-29c-1.9 0-3.5-1.5-3.5-3.5z" fill="url(#gAccent)" opacity="0.88"/>'),
    ("camera", "Camera", "#334155", "#0f172a", "#e2e8f0", "#94a3b8",
     '<path d="M23 16h18l3 5h6a6 6 0 0 1 6 6v19a6 6 0 0 1-6 6H14a6 6 0 0 1-6-6V27a6 6 0 0 1 6-6h6l3-5z" fill="url(#gAccent)"/><circle cx="32" cy="35.5" r="10.5" fill="rgba(255,255,255,0.22)" stroke="#fff" stroke-width="2.4"/><circle cx="32" cy="35.5" r="5" fill="{{LENS}}"/><circle cx="46.5" cy="27.5" r="2.3" fill="#fff" opacity="0.85"/>'),
    ("gallery", "Gallery", "#f43f5e", "#f97316", "#fda4af", "#fdba74",
     '<rect x="11" y="13" width="42" height="38" rx="9" fill="url(#gAccent)" opacity="0.92"/><circle cx="24" cy="25.5" r="4.8" fill="#fef08a"/><path d="M12.5 43.5L26 30l8.5 8.5L42 31l9.5 12.5c0 4-3 7-7 7h-25c-4 0-7-3-7-7z" fill="rgba(255,255,255,0.88)"/>'),
    ("photos", "Photos", "#ec4899", "#3b82f6", "#f9a8d4", "#93c5fd",
     '<path d="M32 32c0-9-4.5-17-10.5-17S14 21 14 27c0 3 2.5 5 6 5h12z" fill="#ef4444" opacity="0.95"/><path d="M32 32c9 0 17-4.5 17-10.5S43 14 37 14c-3 0-5 2.5-5 6v12z" fill="#f59e0b" opacity="0.95"/><path d="M32 32c0 9 4.5 17 10.5 17S50 43 50 37c0-3-2.5-5-6-5H32z" fill="#10b981" opacity="0.95"/><path d="M32 32c-9 0-17 4.5-17 10.5S21 50 27 50c3 0 5-2.5 5-6V32z" fill="#3b82f6" opacity="0.95"/><circle cx="32" cy="32" r="3.6" fill="#fff" opacity="0.9"/>'),
    ("clock", "Clock", "#ea580c", "#f59e0b", "#fdba74", "#fde047",
     '<circle cx="32" cy="32" r="21" fill="none" stroke="url(#gAccent)" stroke-width="5"/><circle cx="32" cy="32" r="15.5" fill="url(#gAccent)" opacity="0.16"/><path d="M32 20v12l8.5 5.5" fill="none" stroke="url(#gAccent)" stroke-width="4.6" stroke-linecap="round" stroke-linejoin="round"/><circle cx="32" cy="32" r="2.8" fill="url(#gAccent)"/>'),
    ("calculator", "Calculator", "#f97316", "#ea580c", "#fdba74", "#fb923c",
     '<rect x="12" y="12" width="40" height="40" rx="10" fill="url(#gAccent)" opacity="0.18" stroke="url(#gAccent)" stroke-width="2.6"/><path d="M23 19v10M18 24h10M37 24h9M19.5 39.5l7 7M26.5 39.5l-7 7M37 40.5h9M37 45.5h9" stroke="url(#gAccent)" stroke-width="3.6" stroke-linecap="round"/>'),
    ("calendar", "Calendar", "#e11d48", "#fb7185", "#fda4af", "#fecdd3",
     '<rect x="11" y="15" width="42" height="39" rx="9" fill="rgba(255,255,255,0.28)" stroke="url(#gAccent)" stroke-width="3"/><path d="M11 24a9 9 0 0 1 9-9h24a9 9 0 0 1 9 9v3H11v-3z" fill="url(#gAccent)"/><rect x="20" y="9" width="4.5" height="10" rx="2.2" fill="url(#gAccent)"/><rect x="39.5" y="9" width="4.5" height="10" rx="2.2" fill="url(#gAccent)"/><text x="32" y="45.5" text-anchor="middle" font-family="Inter,system-ui,sans-serif" font-size="18.5" font-weight="800" fill="{{TEXT}}">30</text>'),
    ("settings", "Settings", "#475569", "#1e293b", "#cbd5e1", "#94a3b8",
     '<path d="M28 11h8l1.6 5.4c1.3.4 2.6 1 3.7 1.7l5.1-2.5 5.6 5.6-2.5 5.1c.7 1.1 1.3 2.4 1.7 3.7L56.6 31.6v8l-5.4 1.6c-.4 1.3-1 2.6-1.7 3.7l2.5 5.1-5.6 5.6-5.1-2.5c-1.1.7-2.4 1.3-3.7 1.7L36 60h-8l-1.6-5.4c-1.3-.4-2.6-1-3.7-1.7l-5.1 2.5-5.6-5.6 2.5-5.1c-.7-1.1-1.3-2.4-1.7-3.7L7.4 39.6v-8l5.4-1.6c.4-1.3 1-2.6 1.7-3.7L12 21.2l5.6-5.6 5.1 2.5c1.1-.7 2.4-1.3 3.7-1.7L28 11z" transform="translate(3,1) scale(0.9)" fill="url(#gAccent)"/><circle cx="32" cy="32.8" r="8.2" fill="{{HOLE}}"/>'),
    ("files", "Files", "#0284c7", "#0ea5e9", "#7dd3fc", "#38bdf8",
     '<path d="M10 21a7 7 0 0 1 7-7h10l5 5.5h15a7 7 0 0 1 7 7V45a7 7 0 0 1-7 7H17a7 7 0 0 1-7-7V21z" fill="url(#gAccent)" opacity="0.72"/><rect x="10" y="25" width="44" height="27" rx="7" fill="url(#gAccent)"/><path d="M18 33h28" stroke="#fff" stroke-width="2.5" stroke-linecap="round" opacity="0.5"/>'),
    ("weather", "Weather", "#0284c7", "#38bdf8", "#7dd3fc", "#fde047",
     '<circle cx="40.5" cy="23.5" r="10.5" fill="#fbbf24"/><path d="M19 46h25a10 10 0 0 0 1.4-19.9A13.5 13.5 0 0 0 19.6 24a11 11 0 0 0-.6 22z" fill="url(#gAccent)" opacity="0.94"/>'),
    ("notes", "Notes", "#d97706", "#f59e0b", "#fde047", "#fbbf24",
     '<rect x="13" y="11" width="38" height="42" rx="8" fill="url(#gAccent)" opacity="0.92"/><path d="M21 24h22M21 32h22M21 40h14" stroke="#fff" stroke-width="3.2" stroke-linecap="round" opacity="0.92"/>'),
    ("music", "Music", "#db2777", "#e11d48", "#f9a8d4", "#fda4af",
     '<path d="M24 41V19.5c0-1.4 1-2.6 2.4-2.9l18-3.8c1.9-.4 3.6 1 3.6 2.9v22.3" fill="none" stroke="url(#gAccent)" stroke-width="4.6" stroke-linecap="round" stroke-linejoin="round"/><ellipse cx="19.5" cy="43.5" rx="6.5" ry="5.5" fill="url(#gAccent)"/><ellipse cx="43.5" cy="39.5" rx="6.5" ry="5.5" fill="url(#gAccent)"/>'),
    ("recorder", "Recorder", "#dc2626", "#f97316", "#fca5a5", "#fdba74",
     '<rect x="24" y="11" width="16" height="26" rx="8" fill="url(#gAccent)"/><path d="M17 31c0 8.3 6.7 15 15 15s15-6.7 15-15M32 46v7M23 53h18" fill="none" stroke="url(#gAccent)" stroke-width="4.2" stroke-linecap="round"/>'),
    ("compass", "Compass", "#e11d48", "#0284c7", "#fb7185", "#7dd3fc",
     '<circle cx="32" cy="32" r="21" fill="none" stroke="{{TEXT}}" stroke-width="3.6" opacity="0.72"/><polygon points="32,14 39,32 32,32 25,32" fill="#f43f5e"/><polygon points="32,50 39,32 32,32 25,32" fill="#38bdf8"/><circle cx="32" cy="32" r="3" fill="#fff"/>'),
    ("chrome", "Chrome", "#2563eb", "#16a34a", "#60a5fa", "#4ade80",
     '<path d="M32 11a21 21 0 0 1 18.2 10.5H32A10.5 10.5 0 0 0 22.9 26.8L13.8 11.1" fill="none"/><circle cx="32" cy="32" r="20.5" fill="none" stroke="#10b981" stroke-width="9" stroke-dasharray="43 86" stroke-dashoffset="-43"/><circle cx="32" cy="32" r="20.5" fill="none" stroke="#f59e0b" stroke-width="9" stroke-dasharray="43 86" stroke-dashoffset="0"/><circle cx="32" cy="32" r="20.5" fill="none" stroke="#ef4444" stroke-width="9" stroke-dasharray="43 86" stroke-dashoffset="-86"/><circle cx="32" cy="32" r="10.2" fill="#fff"/><circle cx="32" cy="32" r="7.8" fill="#2563eb"/>'),
    ("gmail", "Gmail", "#dc2626", "#ea4335", "#fca5a5", "#f87171",
     '<rect x="10" y="16" width="44" height="32" rx="7" fill="rgba(255,255,255,0.22)" stroke="url(#gAccent)" stroke-width="3.6"/><path d="M12.5 19.5L32 34.5l19.5-15" fill="none" stroke="url(#gAccent)" stroke-width="4.8" stroke-linecap="round" stroke-linejoin="round"/><path d="M12.5 19.5V44M51.5 19.5V44" stroke="url(#gAccent)" stroke-width="4.8" stroke-linecap="round"/>'),
    ("maps", "Maps", "#16a34a", "#0284c7", "#4ade80", "#38bdf8",
     '<path d="M32 10c-10 0-18 8-18 17.8C14 40.5 32 55 32 55s18-14.5 18-27.2C50 18 42 10 32 10z" fill="url(#gAccent)"/><path d="M32 10c10 0 18 8 18 17.8 0 1.7-.4 3.4-.9 5.1L32 28V10z" fill="#ef4444" opacity="0.9"/><path d="M32 10C22 10 14 18 14 27.8c0 2.5.7 5 1.8 7.5L32 28V10z" fill="#3b82f6" opacity="0.88"/><circle cx="32" cy="27.5" r="7" fill="#fff"/>'),
    ("drive", "Drive", "#2563eb", "#10b981", "#60a5fa", "#34d399",
     '<path d="M25.5 13h13L53 38H40L25.5 13z" fill="#f59e0b"/><path d="M11 38L24.5 14.5 31 25.8 17.5 49.5 11 38z" fill="#10b981"/><path d="M17.5 49.5L24 38h29l-6.5 11.5h-29z" fill="#3b82f6"/>'),
    ("youtube", "YouTube", "#dc2626", "#ef4444", "#fb7185", "#f87171",
     '<rect x="9" y="16" width="46" height="32" rx="10" fill="url(#gAccent)"/><polygon points="27,24.5 27,39.5 41,32" fill="#fff"/>'),
    ("yt_music", "YT Music", "#dc2626", "#f43f5e", "#f87171", "#fda4af",
     '<circle cx="32" cy="32" r="21" fill="url(#gAccent)"/><circle cx="32" cy="32" r="12.5" fill="none" stroke="#fff" stroke-width="2.4" opacity="0.92"/><polygon points="28.5,26.5 28.5,37.5 38.5,32" fill="#fff"/>'),
    ("play_store", "Play Store", "#0284c7", "#10b981", "#38bdf8", "#4ade80",
     '<path d="M16 12.5c-.7.7-1 1.7-1 3v33c0 1.3.3 2.3 1 3l19-19.5L16 12.5z" fill="#0ea5e9"/><path d="M35 32l8.5-8.5-24-13.5c-1.4-.8-2.6-.5-3.5.5L35 32z" fill="#10b981"/><path d="M35 32l-19 19.5c.9 1 2.1 1.3 3.5.5l24-13.5L35 32z" fill="#ef4444"/><path d="M43.5 23.5L35 32l8.5 8.5 6.8-3.8c2.2-1.2 2.2-4.2 0-5.4l-6.8-3.8z" fill="#f59e0b"/>'),
    ("google_pay", "Google Pay", "#2563eb", "#0ea5e9", "#60a5fa", "#7dd3fc",
     '<path d="M16 33c0-9.4 7.6-17 17-17h4.5c4.7 0 8.5 3.8 8.5 8.5S42.2 33 37.5 33H24" fill="none" stroke="#3b82f6" stroke-width="6.5" stroke-linecap="round"/><path d="M48 31c0 9.4-7.6 17-17 17h-4.5c-4.7 0-8.5-3.8-8.5-8.5" fill="none" stroke="#10b981" stroke-width="6.5" stroke-linecap="round"/><circle cx="44" cy="24" r="4.5" fill="#f59e0b"/><circle cx="20" cy="40" r="4.5" fill="#ef4444"/>'),
    ("whatsapp", "WhatsApp", "#16a34a", "#10b981", "#4ade80", "#34d399",
     '<path d="M32 11c-11.6 0-21 9-21 20.1 0 3.9 1.2 7.5 3.2 10.6L11.5 52l11-2.8c2.9 1.3 6.1 2 9.5 2 11.6 0 21-9 21-20.1S43.6 11 32 11z" fill="url(#gAccent)"/><path d="M24.2 22.8c-.5 0-1.4.2-2.1 1-1.6 1.7-2.2 4.6-.2 8.2 2.4 4.4 6.6 8 11.2 9.5 3.5 1.1 5.9.2 6.8-.9.7-.9.9-2.2.7-2.7-.2-.3-.8-.5-1.7-1l-3.8-1.9c-.6-.3-1.1-.1-1.5.4l-1.3 1.7c-.3.4-.8.5-1.3.2-2.8-1.3-5.2-3.4-6.7-6-.3-.5-.2-1 .2-1.4l1.2-1.4c.4-.4.5-1 .2-1.6l-1.7-3.9c-.4-.8-.9-1.2-1.6-1.2h-.4z" fill="#fff"/>'),
    ("telegram", "Telegram", "#0284c7", "#38bdf8", "#7dd3fc", "#38bdf8",
     '<circle cx="32" cy="32" r="21" fill="url(#gAccent)"/><path d="M44.5 20.5L17.5 31c-1.1.4-1 2 .2 2.3l6.8 2 2.6 8.3c.3 1 1.6 1.2 2.3.4l3.9-4.2 7 5.2c1 .7 2.4.2 2.6-1l4-21.3c.3-1.5-1.1-2.7-2.4-2.2z" fill="#fff"/>'),
    ("instagram", "Instagram", "#e11d48", "#8b5cf6", "#f472b6", "#c084fc",
     '<defs><linearGradient id="igGrad" x1="0" y1="1" x2="1" y2="0"><stop offset="0%" stop-color="#f59e0b"/><stop offset="48%" stop-color="#ec4899"/><stop offset="100%" stop-color="#8b5cf6"/></linearGradient></defs><rect x="12" y="12" width="40" height="40" rx="12" fill="url(#igGrad)"/><circle cx="32" cy="32" r="9.5" fill="none" stroke="#fff" stroke-width="3.6"/><circle cx="43.5" cy="20.5" r="2.6" fill="#fff"/>'),
    ("twitter_x", "X", "#0f172a", "#334155", "#f8fafc", "#cbd5e1",
     '<path d="M16 14h10l7.5 11.2L43 14h5.5L36.2 29.8 50 50H40l-8.4-12.5L21 50h-5.5l13.4-16.2L16 14zm5.2 3.2l20.2 29.6h3.2L24.4 17.2h-3.2z" fill="url(#gAccent)"/>'),
    ("reddit", "Reddit", "#ea580c", "#f97316", "#fdba74", "#fb923c",
     '<circle cx="32" cy="32" r="21" fill="url(#gAccent)"/><path d="M35 20l2-7 7 1.6" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/><circle cx="45" cy="15" r="2.5" fill="#fff"/><ellipse cx="32" cy="34.5" rx="14.5" ry="10.5" fill="#fff"/><circle cx="26.5" cy="33" r="2.4" fill="#ea580c"/><circle cx="37.5" cy="33" r="2.4" fill="#ea580c"/><path d="M26.5 39.2c3 2.4 8 2.4 11 0" fill="none" stroke="#ea580c" stroke-width="2.2" stroke-linecap="round"/>'),
    ("discord", "Discord", "#4f46e5", "#6366f1", "#a5b4fc", "#818cf8",
     '<path d="M22.5 17.5c-4.5 1-8.5 3.5-8.5 3.5C10.8 27 9.5 34.5 10.2 42c3.8 2.8 8 4.4 11.8 5l2.3-3.5c-2.1-.8-3.8-1.8-5.1-3 .7.5 2.5 1.4 4.2 2 5.4 1.9 11.8 1.9 17.2 0 1.7-.6 3.5-1.5 4.2-2-1.3 1.2-3 2.2-5.1 3l2.3 3.5c3.8-.6 8-2.2 11.8-5 .7-7.5-.6-15-3.8-21 0 0-4-2.5-8.5-3.5l-1.5 3c-5-.8-11-.8-16 0l-1.5-3z" fill="url(#gAccent)"/><circle cx="25" cy="32.5" r="3.4" fill="#fff"/><circle cx="39" cy="32.5" r="3.4" fill="#fff"/>'),
    ("linkedin", "LinkedIn", "#0369a1", "#0284c7", "#7dd3fc", "#38bdf8",
     '<rect x="12" y="12" width="40" height="40" rx="10" fill="url(#gAccent)"/><rect x="19.5" y="26.5" width="5.2" height="17" rx="1.6" fill="#fff"/><circle cx="22.1" cy="20.6" r="3.1" fill="#fff"/><path d="M29.2 26.5h5v2.4c1.2-1.8 3.2-2.9 5.8-2.9 4.2 0 6.8 2.7 6.8 7.6V43.5h-5.2v-8.8c0-2.5-1-3.9-3.2-3.9-2.4 0-4 1.6-4 4.1v8.6h-5.2v-17z" fill="#fff"/>'),
    ("snapchat", "Snapchat", "#eab308", "#f59e0b", "#fef08a", "#fde047",
     '<rect x="12" y="12" width="40" height="40" rx="12" fill="url(#gAccent)"/><path d="M32 18c-5.4 0-9.2 3.8-9.2 9.4v3.4c-.6.3-1.6.1-2.3.5-.6.4-.5 1.3.2 1.7.8.4 1.7.7 1.8 1.4-.7 3.6-3.4 6.5-6.6 7.9-.7.3-.8 1.3-.1 1.7 1.8 1 4.2 1.4 5.5 2.4.7.5 1.6 1.5 3.1 1.5 2.1 0 3.7-1.2 7.6-1.2s5.5 1.2 7.6 1.2c1.5 0 2.4-1 3.1-1.5 1.3-1 3.7-1.4 5.5-2.4.7-.4.6-1.4-.1-1.7-3.2-1.4-5.9-4.3-6.6-7.9.1-.7 1-1 1.8-1.4.7-.4.8-1.3.2-1.7-.7-.4-1.7-.2-2.3-.5v-3.4C41.2 21.8 37.4 18 32 18z" fill="#fff" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>'),
    ("spotify", "Spotify", "#16a34a", "#22c55e", "#4ade80", "#86efac",
     '<circle cx="32" cy="32" r="21" fill="url(#gAccent)"/><path d="M19.5 25.5c8.4-2.4 18.2-1.9 25.5 2.1M21.2 33c7-2 15.2-1.5 21.4 1.9M23 40c5.7-1.5 12.1-1.1 17 1.6" fill="none" stroke="{{HOLE_DARK}}" stroke-width="3.8" stroke-linecap="round"/>'),
    ("netflix", "Netflix", "#dc2626", "#b91c1c", "#f87171", "#ef4444",
     '<path d="M19 12h7.2v40H19V12zM37.8 12H45v40h-7.2V12z" fill="#b91c1c"/><path d="M19 12h7.5L45 52h-7.5L19 12z" fill="url(#gAccent)"/>'),
    ("prime_video", "Prime Video", "#0284c7", "#00a8e1", "#38bdf8", "#7dd3fc",
     '<polygon points="24,18 24,38 42,28" fill="url(#gAccent)"/><path d="M15 44c9.5 6.8 24.5 6.8 34 0" fill="none" stroke="url(#gAccent)" stroke-width="4" stroke-linecap="round"/><path d="M44.5 41.5l5.5 2-2.2 5.2" fill="none" stroke="url(#gAccent)" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>'),
    ("github", "GitHub", "#1e293b", "#475569", "#f1f5f9", "#cbd5e1",
     '<path d="M32 11c-11.6 0-21 9.4-21 21 0 9.3 6 17.2 14.4 20 1 .2 1.4-.5 1.4-1v-3.6c-5.8 1.3-7-2.8-7-2.8-1-2.4-2.3-3-2.3-3-1.9-1.3.1-1.3.1-1.3 2 .1 3.2 2.1 3.2 2.1 1.8 3.2 4.8 2.2 6 1.7.2-1.3.7-2.2 1.3-2.7-4.7-.5-9.6-2.3-9.6-10.3 0-2.3.8-4.1 2.1-5.6-.2-.5-.9-2.7.2-5.5 0 0 1.8-.6 5.8 2.2 1.7-.5 3.5-.7 5.3-.7s3.6.2 5.3.7c4-2.8 5.8-2.2 5.8-2.2 1.1 2.8.4 5 .2 5.5 1.3 1.5 2.1 3.3 2.1 5.6 0 8-4.9 9.8-9.6 10.3.8.7 1.4 2 1.4 3.9v5.8c0 .6.4 1.2 1.4 1C47 49.2 53 41.3 53 32c0-11.6-9.4-21-21-21z" fill="url(#gAccent)"/>'),
    ("amazon", "Amazon", "#0f172a", "#f59e0b", "#f8fafc", "#fbbf24",
     '<text x="32" y="34" text-anchor="middle" font-family="Inter,system-ui,sans-serif" font-size="28" font-weight="900" fill="{{TEXT}}">a</text><path d="M16 42.5c9.2 6.8 22.8 6.8 32 0" fill="none" stroke="#f59e0b" stroke-width="4.2" stroke-linecap="round"/><path d="M43 40l6 2-2.2 5.8" fill="none" stroke="#f59e0b" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>'),
    ("phonepe", "PhonePe", "#6d28d9", "#7c3aed", "#c4b5fd", "#a78bfa",
     '<circle cx="32" cy="32" r="21" fill="url(#gAccent)"/><text x="32" y="42.5" text-anchor="middle" font-family="Noto Sans Devanagari,Inter,sans-serif" font-size="28" font-weight="800" fill="#fff">पे</text>'),
    ("paytm", "Paytm", "#0284c7", "#00baf2", "#7dd3fc", "#38bdf8",
     '<rect x="11" y="18" width="42" height="28" rx="7" fill="url(#gAccent)"/><path d="M11 26h42" stroke="#0c4a6e" stroke-width="4" opacity="0.55"/><rect x="17" y="34" width="16" height="4.5" rx="2.2" fill="#fff" opacity="0.92"/><circle cx="44" cy="36.2" r="3.4" fill="#fff" opacity="0.92"/>'),
    ("uber", "Uber", "#0f172a", "#334155", "#f8fafc", "#cbd5e1",
     '<rect x="13" y="13" width="38" height="38" rx="10" fill="url(#gAccent)"/><text x="32" y="40.5" text-anchor="middle" font-family="Inter,system-ui,sans-serif" font-size="24" font-weight="700" fill="{{HOLE}}">U</text>'),
    ("swiggy", "Swiggy", "#f97316", "#ea580c", "#fdba74", "#fb923c",
     '<path d="M32 10c-9.8 0-17 7.6-17 17.2 0 11.4 17 27.8 17 27.8s17-16.4 17-27.8C49 17.6 41.8 10 32 10z" fill="url(#gAccent)"/><path d="M24 27h16l-2.5 5.5H27l7.5 1.5L32 41" fill="none" stroke="#fff" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>'),
    ("zomato", "Zomato", "#dc2626", "#e11d48", "#fda4af", "#fb7185",
     '<rect x="12" y="12" width="40" height="40" rx="12" fill="url(#gAccent)"/><text x="32" y="40" text-anchor="middle" font-family="Inter,system-ui,sans-serif" font-size="22" font-weight="900" font-style="italic" fill="#fff">z</text>'),
    ("wallet", "Wallet", "#0d9488", "#0284c7", "#5eead4", "#7dd3fc",
     '<rect x="12" y="16" width="38" height="12" rx="4" fill="#f59e0b"/><rect x="12" y="21" width="40" height="12" rx="4" fill="#ec4899"/><rect x="10" y="25" width="44" height="24" rx="7" fill="url(#gAccent)"/><rect x="38" y="33" width="12" height="8" rx="3" fill="#fff" opacity="0.85"/>'),
    ("torch", "Flashlight", "#d97706", "#0284c7", "#fde047", "#7dd3fc",
     '<path d="M22 14h20l-4 10H26l-4-10z" fill="#fde047" opacity="0.9"/><rect x="24" y="24" width="16" height="8" rx="2" fill="url(#gAccent)"/><rect x="27" y="32" width="10" height="20" rx="4" fill="url(#gAccent)"/><circle cx="32" cy="40" r="2.2" fill="#fff"/>'),
]


def build_icon_svg(icon_def, mode="day"):
    """Build a crisp 256x256 Liquid Glass squircle SVG (true translucent glass!)."""
    name, label, d1, d2, n1, n2, glyph = icon_def
    is_dark = mode == "night"
    a1, a2 = (n1, n2) if is_dark else (d1, d2)

    glyph_rendered = (
        glyph.replace("{{TEXT}}", "#f8fafc" if is_dark else "#0f172a")
             .replace("{{HOLE}}", "#0f172a" if is_dark else "#f8fafc")
             .replace("{{HOLE_DARK}}", "#052e16" if not is_dark else "#064e3b")
             .replace("{{LENS}}", "#38bdf8" if is_dark else "#0f172a")
    )

    if is_dark:
        glass_top = "rgba(38, 48, 72, 0.56)"
        glass_mid = "rgba(17, 23, 38, 0.64)"
        glass_bot = "rgba(10, 14, 26, 0.72)"
        tint_opacity = "0.28"
        rim_top = "rgba(255, 255, 255, 0.68)"
        rim_mid = "rgba(186, 230, 253, 0.20)"
        rim_bot = "rgba(255, 255, 255, 0.34)"
        spec_opacity = "0.42"
        glyph_shadow = f"drop-shadow(0 6px 14px rgba(0,0,0,0.48)) drop-shadow(0 0 12px {a1}44)"
        outer_glow = f"drop-shadow(0 12px 18px rgba(0,0,0,0.42))"
        inner_frost = "rgba(255, 255, 255, 0.14)"
    else:
        glass_top = "rgba(255, 255, 255, 0.64)"
        glass_mid = "rgba(241, 247, 255, 0.44)"
        glass_bot = "rgba(224, 236, 255, 0.36)"
        tint_opacity = "0.22"
        rim_top = "rgba(255, 255, 255, 0.96)"
        rim_mid = "rgba(255, 255, 255, 0.38)"
        rim_bot = "rgba(186, 214, 255, 0.72)"
        spec_opacity = "0.70"
        glyph_shadow = f"drop-shadow(0 5px 10px {d2}36)"
        outer_glow = "drop-shadow(0 12px 18px rgba(15,23,42,0.16))"
        inner_frost = "rgba(255, 255, 255, 0.55)"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
  <defs>
    <clipPath id="sqClip"><path d="{SQ_256}"/></clipPath>
    <linearGradient id="glassBody" x1="0.1" y1="0" x2="0.9" y2="1">
      <stop offset="0%" stop-color="{glass_top}"/>
      <stop offset="48%" stop-color="{glass_mid}"/>
      <stop offset="100%" stop-color="{glass_bot}"/>
    </linearGradient>
    <radialGradient id="accentCaustic" cx="0.28" cy="0.22" r="0.88">
      <stop offset="0%" stop-color="{a1}" stop-opacity="{tint_opacity}"/>
      <stop offset="55%" stop-color="{a2}" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="{a2}" stop-opacity="0.0"/>
    </radialGradient>
    <radialGradient id="accentBounce" cx="0.82" cy="0.86" r="0.58">
      <stop offset="0%" stop-color="{a2}" stop-opacity="{ '0.32' if is_dark else '0.20' }"/>
      <stop offset="100%" stop-color="{a1}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="rimGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{rim_top}"/>
      <stop offset="32%" stop-color="{rim_mid}"/>
      <stop offset="68%" stop-color="rgba(255,255,255,0.06)"/>
      <stop offset="100%" stop-color="{rim_bot}"/>
    </linearGradient>
    <linearGradient id="prismRim" x1="1" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="rgba(165,243,252,{ '0.45' if is_dark else '0.65' })"/>
      <stop offset="50%" stop-color="rgba(255,255,255,0)"/>
      <stop offset="100%" stop-color="rgba(245,208,254,{ '0.35' if is_dark else '0.52' })"/>
    </linearGradient>
    <linearGradient id="topGloss" x1="0.2" y1="0" x2="0.55" y2="1">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="{spec_opacity}"/>
      <stop offset="55%" stop-color="#ffffff" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="botGloss" x1="0.5" y1="1" x2="0.5" y2="0.5">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="{ '0.18' if is_dark else '0.42' }"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="gAccent" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{a1}"/>
      <stop offset="100%" stop-color="{a2}"/>
    </linearGradient>
    <filter id="blurSoft" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="8"/>
    </filter>
    <filter id="blurTight" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="2.5"/>
    </filter>
  </defs>

  <g style="filter: {outer_glow};">
    <!-- Base translucent liquid glass body -->
    <path d="{SQ_256}" fill="url(#glassBody)"/>
    <g clip-path="url(#sqClip)">
      <!-- Internal refractive tint & bottom caustic bounce -->
      <path d="{SQ_256}" fill="url(#accentCaustic)"/>
      <path d="{SQ_256}" fill="url(#accentBounce)"/>
      <!-- Soft internal frosted orb highlight -->
      <ellipse cx="78" cy="64" rx="88" ry="52" fill="#ffffff" opacity="{ '0.16' if is_dark else '0.46' }" filter="url(#blurSoft)"/>
      <!-- Subtle curved top glass lens sheen -->
      <ellipse cx="128" cy="40" rx="115" ry="58" fill="url(#topGloss)"/>
      <!-- Lower bounce light -->
      <ellipse cx="128" cy="222" rx="92" ry="30" fill="url(#botGloss)" filter="url(#blurSoft)"/>
      <!-- Recessed bevel ring -->
      <path d="{SQ_INNER_256}" fill="none" stroke="{inner_frost}" stroke-width="2.2"/>
      <!-- Chromatic dispersion micro-edge -->
      <path d="{SQ_CORE_256}" fill="none" stroke="url(#prismRim)" stroke-width="1.8" opacity="0.65"/>
    </g>

    <!-- Custom molded vector glyph -->
    <g transform="translate(47.36,47.36) scale(2.52)" style="filter: {glyph_shadow};">
      {glyph_rendered}
    </g>

    <!-- Crisp liquid glass outer specular rim -->
    <path d="{SQ_256}" fill="none" stroke="url(#rimGrad)" stroke-width="3.2"/>
    <!-- Top-left razor specular catch -->
    <path d="M 52 38 Q 128 16 204 38" fill="none" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round" opacity="{ '0.58' if is_dark else '0.92' }" filter="url(#blurTight)"/>
  </g>
</svg>'''


def build_glass_back_svg(mode="day"):
    """Empty Liquid Glass squircle plate used as universal iconback for ALL unthemed apps."""
    is_dark = mode == "night"
    if is_dark:
        g1, g2, g3 = "rgba(38,48,74,0.62)", "rgba(15,21,36,0.70)", "rgba(8,12,24,0.80)"
        rim1, rim2 = "rgba(255,255,255,0.66)", "rgba(186,230,253,0.34)"
        orb_op = "0.18"
        shadow = "drop-shadow(0 12px 18px rgba(0,0,0,0.44))"
    else:
        g1, g2, g3 = "rgba(255,255,255,0.70)", "rgba(238,245,255,0.52)", "rgba(218,232,255,0.46)"
        rim1, rim2 = "rgba(255,255,255,0.96)", "rgba(147,197,253,0.76)"
        orb_op = "0.52"
        shadow = "drop-shadow(0 12px 18px rgba(15,23,42,0.16))"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
  <defs>
    <clipPath id="sqClip"><path d="{SQ_256}"/></clipPath>
    <linearGradient id="glassBody" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{g1}"/>
      <stop offset="50%" stop-color="{g2}"/>
      <stop offset="100%" stop-color="{g3}"/>
    </linearGradient>
    <linearGradient id="rimGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{rim1}"/>
      <stop offset="40%" stop-color="rgba(255,255,255,0.18)"/>
      <stop offset="100%" stop-color="{rim2}"/>
    </linearGradient>
    <filter id="b8"><feGaussianBlur stdDeviation="8"/></filter>
  </defs>
  <g style="filter:{shadow};">
    <path d="{SQ_256}" fill="url(#glassBody)"/>
    <g clip-path="url(#sqClip)">
      <ellipse cx="82" cy="64" rx="90" ry="54" fill="#fff" opacity="{orb_op}" filter="url(#b8)"/>
      <path d="{SQ_INNER_256}" fill="none" stroke="rgba(255,255,255,{ '0.16' if is_dark else '0.58' })" stroke-width="2.2"/>
    </g>
    <path d="{SQ_256}" fill="none" stroke="url(#rimGrad)" stroke-width="3.2"/>
  </g>
</svg>'''


def build_glass_upon_svg(mode="day"):
    """Liquid Glass refractive overlay placed ON TOP of every unthemed app icon."""
    is_dark = mode == "night"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
  <defs>
    <clipPath id="sqClip"><path d="{SQ_256}"/></clipPath>
    <linearGradient id="topSheen" x1="0.15" y1="0" x2="0.6" y2="1">
      <stop offset="0%" stop-color="#fff" stop-opacity="{ '0.32' if is_dark else '0.48' }"/>
      <stop offset="52%" stop-color="#fff" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="botSheen" x1="0.5" y1="1" x2="0.5" y2="0.6">
      <stop offset="0%" stop-color="#fff" stop-opacity="{ '0.16' if is_dark else '0.34' }"/>
      <stop offset="100%" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="rim" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="rgba(255,255,255,{ '0.72' if is_dark else '0.96' })"/>
      <stop offset="30%" stop-color="rgba(186,230,253,{ '0.26' if is_dark else '0.48' })"/>
      <stop offset="68%" stop-color="rgba(255,255,255,0.06)"/>
      <stop offset="100%" stop-color="rgba(245,208,254,{ '0.34' if is_dark else '0.58' })"/>
    </linearGradient>
    <filter id="b2"><feGaussianBlur stdDeviation="2.2"/></filter>
  </defs>
  <g clip-path="url(#sqClip)">
    <ellipse cx="128" cy="40" rx="115" ry="56" fill="url(#topSheen)"/>
    <ellipse cx="128" cy="224" rx="92" ry="28" fill="url(#botSheen)"/>
    <path d="{SQ_INNER_256}" fill="none" stroke="rgba(255,255,255,{ '0.20' if is_dark else '0.45' })" stroke-width="2.0"/>
  </g>
  <path d="{SQ_256}" fill="none" stroke="url(#rim)" stroke-width="3.4"/>
  <path d="M 52 38 Q 128 16 204 38" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" opacity="{ '0.54' if is_dark else '0.88' }" filter="url(#b2)"/>
</svg>'''


def build_glass_mask_svg():
    """ADW/Nova/Lawnchair/Apex DST_OUT iconmask: OPAQUE outside squircle, TRANSPARENT inside."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
  <path fill="#000000" fill-rule="evenodd" d="M 0 0 H 256 V 256 H 0 Z {SQ_MASK_256}"/>
</svg>'''


def build_app_launcher_svg():
    """Icon for the Liquid Glass Icon Pack companion app itself (frosted droplet gem)."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="50%" stop-color="#6366f1"/>
      <stop offset="100%" stop-color="#ec4899"/>
    </linearGradient>
    <linearGradient id="drop" x1="0.2" y1="0" x2="0.8" y2="1">
      <stop offset="0%" stop-color="rgba(255,255,255,0.92)"/>
      <stop offset="50%" stop-color="rgba(224,242,254,0.48)"/>
      <stop offset="100%" stop-color="rgba(255,255,255,0.22)"/>
    </linearGradient>
    <clipPath id="c"><path d="{SQ_256}"/></clipPath>
  </defs>
  <path d="{SQ_256}" fill="url(#bg)"/>
  <g clip-path="url(#c)">
    <circle cx="80" cy="70" r="88" fill="#ffffff" opacity="0.22"/>
    <circle cx="195" cy="190" r="85" fill="#f472b6" opacity="0.32"/>
    <ellipse cx="128" cy="40" rx="115" ry="54" fill="#ffffff" opacity="0.28"/>
  </g>
  <path d="M128 58 C128 58 76 118 76 156 C76 184.7 99.3 208 128 208 C156.7 208 180 184.7 180 156 C180 118 128 58 128 58 Z"
        fill="url(#drop)" stroke="rgba(255,255,255,0.92)" stroke-width="4.5"/>
  <path d="M102 146 C100 130 110 112 120 100" fill="none" stroke="#ffffff" stroke-width="7" stroke-linecap="round" opacity="0.82"/>
  <circle cx="104" cy="164" r="5" fill="#ffffff" opacity="0.9"/>
  <path d="{SQ_256}" fill="none" stroke="rgba(255,255,255,0.75)" stroke-width="4"/>
</svg>'''


def wallpaper_html(theme):
    """Lush 1080x2400 Liquid Glass wallpaper HTML rendered by Chromium."""
    themes = {
        "aurora_day": {
            "bg": "radial-gradient(circle at 18% 12%, #d8f4ff 0%, #eef2ff 36%, #fce7f3 72%, #e0f2fe 100%)",
            "blobs": [
                ("12%", "14%", "680px", "680px", "rgba(56,189,248,0.48)"),
                ("82%", "22%", "640px", "640px", "rgba(192,132,252,0.44)"),
                ("28%", "62%", "760px", "760px", "rgba(244,114,182,0.34)"),
                ("84%", "78%", "700px", "700px", "rgba(45,212,191,0.42)"),
                ("50%", "40%", "540px", "540px", "rgba(255,255,255,0.78)"),
            ],
            "glass_fill": "linear-gradient(145deg, rgba(255,255,255,0.52) 0%, rgba(255,255,255,0.12) 60%, rgba(186,230,253,0.28) 100%)",
            "glass_border": "rgba(255,255,255,0.85)",
            "glass_shadow": "0 40px 100px rgba(59,130,246,0.16), inset 0 2px 3px rgba(255,255,255,0.95)",
        },
        "aurora_night": {
            "bg": "radial-gradient(circle at 20% 10%, #101f44 0%, #090d1f 45%, #120b28 76%, #050812 100%)",
            "blobs": [
                ("16%", "18%", "700px", "700px", "rgba(56,189,248,0.32)"),
                ("86%", "28%", "680px", "680px", "rgba(168,85,247,0.34)"),
                ("22%", "70%", "780px", "780px", "rgba(236,72,153,0.22)"),
                ("78%", "82%", "720px", "720px", "rgba(20,184,166,0.28)"),
                ("50%", "45%", "460px", "460px", "rgba(99,102,241,0.24)"),
            ],
            "glass_fill": "linear-gradient(145deg, rgba(255,255,255,0.14) 0%, rgba(255,255,255,0.03) 55%, rgba(125,211,252,0.10) 100%)",
            "glass_border": "rgba(224,242,254,0.34)",
            "glass_shadow": "0 48px 120px rgba(0,0,0,0.55), inset 0 2px 4px rgba(255,255,255,0.32)",
        },
        "ocean_day": {
            "bg": "linear-gradient(160deg, #e0f7ff 0%, #bae6fd 35%, #dbeafe 70%, #f0f9ff 100%)",
            "blobs": [
                ("20%", "24%", "760px", "760px", "rgba(14,165,233,0.42)"),
                ("80%", "15%", "620px", "620px", "rgba(45,212,191,0.38)"),
                ("70%", "66%", "800px", "800px", "rgba(99,102,241,0.26)"),
                ("18%", "86%", "660px", "660px", "rgba(125,211,252,0.52)"),
            ],
            "glass_fill": "linear-gradient(155deg, rgba(255,255,255,0.58) 0%, rgba(255,255,255,0.14) 55%, rgba(56,189,248,0.24) 100%)",
            "glass_border": "rgba(255,255,255,0.9)",
            "glass_shadow": "0 36px 90px rgba(2,132,199,0.18), inset 0 2px 4px rgba(255,255,255,0.95)",
        },
        "ocean_night": {
            "bg": "linear-gradient(165deg, #041527 0%, #071b34 38%, #04242b 72%, #020814 100%)",
            "blobs": [
                ("22%", "22%", "760px", "760px", "rgba(14,165,233,0.30)"),
                ("84%", "18%", "640px", "640px", "rgba(45,212,191,0.26)"),
                ("76%", "72%", "820px", "820px", "rgba(59,130,246,0.28)"),
                ("14%", "80%", "660px", "660px", "rgba(16,185,129,0.18)"),
            ],
            "glass_fill": "linear-gradient(155deg, rgba(186,230,253,0.16) 0%, rgba(255,255,255,0.02) 55%, rgba(45,212,191,0.12) 100%)",
            "glass_border": "rgba(186,230,253,0.34)",
            "glass_shadow": "0 48px 120px rgba(0,0,0,0.62), inset 0 2px 4px rgba(224,242,254,0.30)",
        },
    }[theme]

    blobs_html = "".join(
        f'<div style="position:absolute;left:{x};top:{y};width:{w};height:{h};'
        f'transform:translate(-50%,-50%);border-radius:50%;'
        f'background:radial-gradient(circle, {c} 0%, transparent 70%);'
        f'filter:blur(72px);"></div>'
        for x, y, w, h, c in themes["blobs"]
    )
    gf, gb, gs = themes["glass_fill"], themes["glass_border"], themes["glass_shadow"]

    return f'''<!DOCTYPE html><html><body style="margin:0;padding:0;width:1080px;height:2400px;overflow:hidden;position:relative;background:{themes['bg']};">
      {blobs_html}
      <!-- Floating liquid glass orbs / lenses -->
      <div style="position:absolute;left:-140px;top:360px;width:760px;height:760px;border-radius:42% 58% 62% 38% / 44% 40% 60% 56%;background:{gf};border:2.5px solid {gb};box-shadow:{gs};backdrop-filter:blur(42px);transform:rotate(-18deg);"></div>
      <div style="position:absolute;right:-190px;top:880px;width:860px;height:860px;border-radius:58% 42% 46% 54% / 52% 62% 38% 48%;background:{gf};border:2.5px solid {gb};box-shadow:{gs};backdrop-filter:blur(48px);transform:rotate(24deg);"></div>
      <div style="position:absolute;left:90px;top:1560px;width:620px;height:620px;border-radius:50%;background:{gf};border:2.5px solid {gb};box-shadow:{gs};backdrop-filter:blur(36px);"></div>
      <div style="position:absolute;right:120px;top:240px;width:280px;height:280px;border-radius:50%;background:{gf};border:2px solid {gb};box-shadow:{gs};backdrop-filter:blur(26px);"></div>
      <!-- Flowing specular ribbon -->
      <div style="position:absolute;left:-220px;top:1060px;width:1520px;height:260px;border-radius:160px;background:{gf};border:2px solid {gb};box-shadow:{gs};backdrop-filter:blur(22px);transform:rotate(-22deg);opacity:0.78;"></div>
      <!-- Subtle soft sheen -->
      <div style="position:absolute;inset:0;background:radial-gradient(circle at 50% 0%, rgba(255,255,255,0.18), transparent 55%);"></div>
    </body></html>'''


def render_svg_to_png(page, svg_str, out_path, size=256):
    html = f'<!DOCTYPE html><html><body style="margin:0;padding:0;background:transparent;width:{size}px;height:{size}px;overflow:hidden;">{svg_str}</body></html>'
    page.set_viewport_size({"width": size, "height": size})
    page.set_content(html, wait_until="load")
    page.screenshot(path=str(out_path), omit_background=True, clip={"x": 0, "y": 0, "width": size, "height": size})


def make_contact_sheet(mode, wall_path, out_path, start=0, end=24):
    """Compose a realistic phone-wallpaper showcase of the Liquid Glass icons."""
    wall = Image.open(wall_path).convert("RGBA").resize((1080, 1460), Image.Resampling.LANCZOS)
    cols = 4
    icon_sz = 188
    gap_x = (1080 - cols * icon_sz) // (cols + 1)
    y_start = 90
    row_h = 225
    src_dir = NIGHT_DIR if mode == "night" else DAY_DIR
    subset = ICONS[start:end]
    for idx, icon_def in enumerate(subset):
        name, label = icon_def[0], icon_def[1]
        r, c = divmod(idx, cols)
        x = gap_x + c * (icon_sz + gap_x)
        y = y_start + r * row_h
        im = Image.open(src_dir / f"{name}.png").convert("RGBA").resize((icon_sz, icon_sz), Image.Resampling.LANCZOS)
        wall.alpha_composite(im, (x, y))
    wall.convert("RGB").save(out_path, quality=92)


def main():
    print(f"Generating {len(ICONS)} custom Liquid Glass icons (Day + Night) + masks + 4 wallpapers...")
    manifest = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(device_scale_factor=1)

        # 1. Custom icons (Day + Night)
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
            manifest.append({"name": name, "label": label, "day1": icon_def[2], "day2": icon_def[3],
                             "night1": icon_def[4], "night2": icon_def[5]})
            if idx % 11 == 0 or idx == len(ICONS):
                print(f"  Rendered {idx}/{len(ICONS)} icon pairs")

        # 2. Universal mask system (for ALL unthemed Android apps!)
        for mode, res_dir in [("day", DAY_DIR), ("night", NIGHT_DIR)]:
            b_svg = build_glass_back_svg(mode)
            u_svg = build_glass_upon_svg(mode)
            render_svg_to_png(page, b_svg, res_dir / "glass_back.png", size=256)
            render_svg_to_png(page, u_svg, res_dir / "glass_upon.png", size=256)
            (MASK_EXPORT_DIR / f"glass_back_{mode}.png").write_bytes((res_dir / "glass_back.png").read_bytes())
            (MASK_EXPORT_DIR / f"glass_upon_{mode}.png").write_bytes((res_dir / "glass_upon.png").read_bytes())

        # Shared DST_OUT mask (transparent inside squircle, opaque black outside)
        render_svg_to_png(page, build_glass_mask_svg(), DAY_DIR / "glass_mask.png", size=256)
        (MASK_EXPORT_DIR / "glass_mask.png").write_bytes((DAY_DIR / "glass_mask.png").read_bytes())

        # 3. Companion app launcher icon
        render_svg_to_png(page, build_app_launcher_svg(), DAY_DIR / "ic_launcher_art.png", size=256)
        (ROOT / "export" / "ic_launcher.png").write_bytes((DAY_DIR / "ic_launcher_art.png").read_bytes())
        # Also save drawable-xxxhdpi legacy icon
        xxxhdpi = RES / "mipmap-xxxhdpi"
        xxxhdpi.mkdir(parents=True, exist_ok=True)
        render_svg_to_png(page, build_app_launcher_svg(), xxxhdpi / "ic_launcher.png", size=192)
        render_svg_to_png(page, build_app_launcher_svg(), xxxhdpi / "ic_launcher_round.png", size=192)

        # 4. 4 High-resolution Liquid Glass Wallpapers (Day + Night)
        page.set_viewport_size({"width": 1080, "height": 2400})
        for wname in ["aurora_day", "aurora_night", "ocean_day", "ocean_night"]:
            page.set_content(wallpaper_html(wname), wait_until="load")
            page.wait_for_timeout(150)
            tmp_png = PREVIEW_DIR / f"wall_{wname}.png"
            page.screenshot(path=str(tmp_png))
            im = Image.open(tmp_png).convert("RGB")
            jpg_res = DAY_DIR / f"wall_{wname}.jpg"
            im.save(jpg_res, format="JPEG", quality=88, optimize=True)
            (WALL_EXPORT_DIR / f"wall_{wname}.jpg").write_bytes(jpg_res.read_bytes())
            tmp_png.unlink(missing_ok=True)
            print(f"  Rendered wallpaper wall_{wname}.jpg ({jpg_res.stat().st_size // 1024} KB)")

        browser.close()

    # 5. Contact sheets for visual QA (all 44 icons!)
    make_contact_sheet("day", DAY_DIR / "wall_aurora_day.jpg", PREVIEW_DIR / "sheet_day.jpg", 0, 24)
    make_contact_sheet("day", DAY_DIR / "wall_ocean_day.jpg", PREVIEW_DIR / "sheet_day_2.jpg", 24, 44)
    make_contact_sheet("night", DAY_DIR / "wall_aurora_night.jpg", PREVIEW_DIR / "sheet_night.jpg", 0, 24)
    make_contact_sheet("night", DAY_DIR / "wall_ocean_night.jpg", PREVIEW_DIR / "sheet_night_2.jpg", 24, 44)

    # Save manifest JSON
    (ROOT / "export" / "icons.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    # 6. Export downloadable ZIP bundle (Day/Night PNGs + SVGs + Masks + Wallpapers)
    zip_path = ROOT / "LiquidGlass-Icons-DayNight.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for file in sorted((ROOT / "export").rglob("*")):
            if file.is_file():
                zf.write(file, arcname=file.relative_to(ROOT / "export"))
    print(f"Done! Created {zip_path} ({zip_path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
