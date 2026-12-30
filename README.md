# Liquid Glass Icon Pack

Translucent **Liquid Glass** icon pack for Android featuring automatic **Day & Night** theming, **universal masking for ALL Android apps**, and matching **Day/Night live wallpapers**.

## Download (v4.0.0 — ColorOS Edition, 70 Clear White Icons)

- **[Download LiquidGlass-IconPack.apk (6.0 MB)](https://github.com/Bishal-077/LiquidGlass-IconPack/raw/refs/heads/main/releases/v4.0.0/LiquidGlass-IconPack.apk)** — Signed Android APK (Android 7.0+ / API 24–35)
- **[Download LiquidGlass-Icons-DayNight.zip (6.3 MB)](https://github.com/Bishal-077/LiquidGlass-IconPack/raw/refs/heads/main/releases/v4.0.0/LiquidGlass-Icons-DayNight.zip)** — Full 70 Day & Night PNGs, SVGs, masks, and wallpapers

> Zero color, razor-thin Fresnel rims, **borderless fallback** (`scale="1.0"`, no dark border frame around unmapped Play Store apps on ColorOS), **26 new custom icons** from real ColorOS setups, and a built-in **Copy Missing App IDs** button inside the app.

## Features

- **44 Custom Liquid Glass Icons × 2 Themes (88 PNGs + 88 SVGs)**
  - **Day (`drawable-nodpi/`):** Frosted pearl crystal glass with crisp specular highlights.
  - **Night (`drawable-night-nodpi/`):** Smoked obsidian glass with luminous accents.
  - Includes System, Google, Social, Media, and Indian daily apps (`phonepe`, `paytm`, `swiggy`, `zomato`, `google_pay`, `whatsapp`, `instagram`, etc.).
- **Works for ALL Apps (Universal Masking)**
  - `appfilter.xml` combines `133` multi-OEM component mappings (Pixel, Samsung, OnePlus, Xiaomi, Nothing, Motorola, AOSP) with `glass_back`, `glass_mask` (`DST_OUT`), `glass_upon`, and `scale="0.72"` so every unthemed app on your phone is wrapped in Liquid Glass.
- **Auto Day/Night Live Wallpaper**
  - Includes **Aurora** (Day/Night) and **Ocean** (Day/Night) `1080×2400` wallpapers plus `LiquidGlassWallpaperService`, which flips automatically with system Dark Mode and adds subtle parallax sheen.
- **Companion App**
  - Searchable **Icons** grid with Day vs. Night side-by-side preview
  - **All Apps** tab that renders every installed app on your phone through the live Liquid Glass mask compositor
  - **Walls** tab for 1-tap static or auto Day/Night live wallpaper
  - **Apply** tab with launcher detection
- **Android 13+ Adaptive & Monochrome Launcher Icon**

## Preview

| Day Glass | Night Glass |
| :---: | :---: |
| ![Day Glass Icons](preview/sheet_day.jpg) | ![Night Glass Icons](preview/sheet_night.jpg) |
| ![Day Glass Icons 2](preview/sheet_day_2.jpg) | ![Night Glass Icons 2](preview/sheet_night_2.jpg) |

## How to Apply

1. Install **`LiquidGlass-IconPack.apk`**.
2. Apply in your launcher:
   - **Nova / Lawnchair / Niagara / Smart / Action / Hyperion / Apex:** Launcher Settings → Icon Pack → **Liquid Glass**
   - **Samsung One UI:** Good Lock → Theme Park → Icon → Create New → Iconpack → **Liquid Glass**
   - **OnePlus / OxygenOS / Nothing OS:** Home Settings → Icons → **Liquid Glass**
3. For the matching auto-switching wallpaper: open **Liquid Glass** → **Walls** → **Set Auto Day/Night Live Wallpaper**.

## Build From Source

```bash
python3 tools/generate_assets.py   # Renders Day/Night PNGs, SVGs, masks & wallpapers
python3 tools/generate_xml.py      # Generates appfilter.xml, drawable.xml & icon_pack.xml
bash build_apk.sh                  # Compiles, aligns & signs LiquidGlass-IconPack.apk
```
