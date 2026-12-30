package com.bishal.liquidglass.icons;

import android.app.Activity;
import android.app.AlertDialog;
import android.app.WallpaperManager;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.ComponentName;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.content.res.Configuration;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.ColorMatrix;
import android.graphics.ColorMatrixColorFilter;
import android.graphics.Paint;
import android.graphics.PorterDuff;
import android.graphics.PorterDuffXfermode;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.graphics.drawable.BitmapDrawable;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.GradientDrawable;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.text.Editable;
import android.text.TextWatcher;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.view.WindowManager;
import android.widget.BaseAdapter;
import android.widget.Button;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.GridView;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * Liquid Glass Icon Pack Companion App
 * Zero external dependencies — native Android Views styled with real translucent glass surfaces,
 * live Day/Night wallpaper preview, universal "All Apps" glass masking preview, and launcher apply tools.
 */
public class MainActivity extends Activity {

    private static final String[] ICON_NAMES = {
        "phone", "messages", "contacts", "camera", "gallery", "photos", "clock",
        "calculator", "calendar", "settings", "files", "weather", "notes", "music",
        "recorder", "compass", "torch", "chrome", "edge", "google_search", "gemini",
        "chatgpt", "gmail", "google_docs", "google_news", "maps", "drive",
        "youtube", "yt_music", "play_store", "google_pay", "wallet", "whatsapp",
        "telegram", "instagram", "twitter_x", "reddit", "discord", "linkedin",
        "snapchat", "spotify", "netflix", "prime_video", "github", "amazon",
        "phonepe", "paytm", "uber", "rapido", "swiggy", "zomato", "ntes", "railone",
        "where_is_my_train", "railradar", "railvista", "finshots", "adda247",
        "practicemock", "freejobalert", "english_dict", "etbfsi", "realme_link",
        "jiohome", "thoughts", "quotes_app", "good_air", "skipii", "nuvio", "bitchord"
    };

    private static final String[][] LAUNCHERS = {
        {"ColorOS / System Launcher", "com.android.launcher", ""},
        {"OPPO Launcher", "com.oppo.launcher", ""},
        {"OnePlus / Oplus Launcher", "com.oplus.launcher", ""},
        {"Nova Launcher", "com.teslacoilsw.launcher", "com.teslacoilsw.launcher.NovaShortcutHandler"},
        {"Lawnchair", "app.lawnchair", ""},
        {"Lawnchair Play", "app.lawnchair.play", ""},
        {"Niagara Launcher", "bitpit.launcher", ""},
        {"Smart Launcher", "ginlemon.flowerfree", ""},
        {"Action Launcher", "com.actionlauncher.playstore", ""},
        {"Hyperion", "projekt.launcher", ""},
        {"Apex Launcher", "com.anddoes.launcher", ""},
        {"Microsoft Launcher", "com.microsoft.launcher", ""},
        {"ADW Launcher", "org.adw.launcher", ""},
        {"POCO Launcher", "com.mi.android.globallauncher", ""},
        {"Nothing Launcher", "com.nothing.launcher", ""},
    };

    private int themeMode = 0; // 0=Auto, 1=Day, 2=Night
    private int currentTab = 0; // 0=Icons, 1=All Apps, 2=Wallpapers, 3=Apply
    private String searchQuery = "";
    private final Handler uiHandler = new Handler(Looper.getMainLooper());

    private FrameLayout rootFrame;
    private ImageView bgWallpaper;
    private LinearLayout contentHost;
    private LinearLayout tabBar;
    private LinearLayout modeToggle;
    private TextView heroSubtitle;

    private List<AppEntry> cachedPhoneApps;
    private final Map<String, Bitmap> maskedCache = new HashMap<>();
    private boolean lastMaskedNight = false;

    private static class AppEntry {
        String label;
        String pkg;
        String activity;
        Drawable rawIcon;
        String customDrawableName;
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        // Handle edge-to-edge transparent system bars cleanly
        Window w = getWindow();
        w.addFlags(WindowManager.LayoutParams.FLAG_DRAWS_SYSTEM_BAR_BACKGROUNDS);
        w.setStatusBarColor(Color.TRANSPARENT);
        w.setNavigationBarColor(Color.TRANSPARENT);
        if (Build.VERSION.SDK_INT >= 30) {
            w.setDecorFitsSystemWindows(true);
        }
        buildUi();
        renderCurrentTab();
    }

    @Override
    public void onConfigurationChanged(Configuration newConfig) {
        super.onConfigurationChanged(newConfig);
        if (themeMode == 0) {
            maskedCache.clear();
            applyThemeChrome();
            renderCurrentTab();
        }
    }

    private boolean isNightActive() {
        if (themeMode == 1) return false;
        if (themeMode == 2) return true;
        int mask = getResources().getConfiguration().uiMode & Configuration.UI_MODE_NIGHT_MASK;
        return mask == Configuration.UI_MODE_NIGHT_YES;
    }

    private Configuration configForMode(boolean night) {
        Configuration cfg = new Configuration(getResources().getConfiguration());
        cfg.uiMode = (cfg.uiMode & ~Configuration.UI_MODE_NIGHT_MASK)
                | (night ? Configuration.UI_MODE_NIGHT_YES : Configuration.UI_MODE_NIGHT_NO);
        return cfg;
    }

    private Drawable loadThemedDrawable(String resName, boolean night) {
        int id = getResources().getIdentifier(resName, "drawable", getPackageName());
        if (id == 0) return null;
        return createConfigurationContext(configForMode(night)).getDrawable(id);
    }

    private Bitmap loadThemedBitmap(String resName, boolean night) {
        Drawable d = loadThemedDrawable(resName, night);
        if (d == null) return null;
        if (d instanceof BitmapDrawable) return ((BitmapDrawable) d).getBitmap();
        int sz = 192;
        Bitmap bmp = Bitmap.createBitmap(sz, sz, Bitmap.Config.ARGB_8888);
        Canvas c = new Canvas(bmp);
        d.setBounds(0, 0, sz, sz);
        d.draw(c);
        return bmp;
    }

    private int dp(int val) {
        return (int) TypedValue.applyDimension(
                TypedValue.COMPLEX_UNIT_DIP, val, getResources().getDisplayMetrics());
    }

    private GradientDrawable glassCard(boolean night, int radiusDp, float alphaBoost) {
        GradientDrawable gd = new GradientDrawable();
        gd.setCornerRadius(dp(radiusDp));
        if (night) {
            int a = Math.min(255, (int) (145 + alphaBoost * 60));
            gd.setColor(Color.argb(a, 15, 23, 42));
            gd.setStroke(dp(1), Color.argb(85, 186, 230, 253));
        } else {
            int a = Math.min(255, (int) (165 + alphaBoost * 55));
            gd.setColor(Color.argb(a, 255, 255, 255));
            gd.setStroke(dp(1), Color.argb(225, 255, 255, 255));
        }
        return gd;
    }

    private String prettyName(String raw) {
        String s = raw.replace("yt_music", "YT Music")
                      .replace("twitter_x", "X")
                      .replace("google_pay", "GPay")
                      .replace("play_store", "Play Store")
                      .replace("prime_video", "Prime")
                      .replace("phonepe", "PhonePe")
                      .replace("whatsapp", "WhatsApp")
                      .replace("youtube", "YouTube")
                      .replace("linkedin", "LinkedIn")
                      .replace("github", "GitHub")
                      .replace("_", " ");
        if (s.isEmpty()) return s;
        return Character.toUpperCase(s.charAt(0)) + s.substring(1);
    }

    private void buildUi() {
        rootFrame = new FrameLayout(this);

        // Live wallpaper backdrop
        bgWallpaper = new ImageView(this);
        bgWallpaper.setScaleType(ImageView.ScaleType.CENTER_CROP);
        rootFrame.addView(bgWallpaper, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));

        // Main vertical shell
        LinearLayout shell = new LinearLayout(this);
        shell.setOrientation(LinearLayout.VERTICAL);
        shell.setPadding(dp(14), dp(14), dp(14), dp(10));

        // Header bar
        LinearLayout header = new LinearLayout(this);
        header.setOrientation(LinearLayout.HORIZONTAL);
        header.setGravity(Gravity.CENTER_VERTICAL);
        header.setPadding(dp(6), dp(4), dp(6), dp(10));

        LinearLayout titleCol = new LinearLayout(this);
        titleCol.setOrientation(LinearLayout.VERTICAL);
        TextView title = new TextView(this);
        title.setText("Liquid Glass");
        title.setTextSize(TypedValue.COMPLEX_UNIT_SP, 24);
        title.setTypeface(Typeface.DEFAULT_BOLD);
        title.setTag("text_primary");
        titleCol.addView(title);

        heroSubtitle = new TextView(this);
        heroSubtitle.setText("70 Custom Clear Glass • ColorOS & Day/Night");
        heroSubtitle.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12);
        heroSubtitle.setTag("text_secondary");
        titleCol.addView(heroSubtitle);

        header.addView(titleCol, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));

        // Auto / Day / Night pill switcher
        modeToggle = new LinearLayout(this);
        modeToggle.setOrientation(LinearLayout.HORIZONTAL);
        modeToggle.setPadding(dp(3), dp(3), dp(3), dp(3));
        header.addView(modeToggle);
        shell.addView(header);

        // Dynamic content area
        contentHost = new LinearLayout(this);
        contentHost.setOrientation(LinearLayout.VERTICAL);
        shell.addView(contentHost, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f));

        // Bottom frosted glass navigation bar
        tabBar = new LinearLayout(this);
        tabBar.setOrientation(LinearLayout.HORIZONTAL);
        tabBar.setPadding(dp(6), dp(6), dp(6), dp(6));
        LinearLayout.LayoutParams tabLp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        tabLp.topMargin = dp(10);
        shell.addView(tabBar, tabLp);

        rootFrame.addView(shell, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        setContentView(rootFrame);
        applyThemeChrome();
    }

    private void applyThemeChrome() {
        boolean night = isNightActive();
        SharedPreferences prefs = getSharedPreferences(LiquidGlassWallpaperService.PREFS, MODE_PRIVATE);
        String style = prefs.getString(LiquidGlassWallpaperService.KEY_WALL_STYLE, "aurora");
        int wallRes = "ocean".equals(style)
                ? (night ? R.drawable.wall_ocean_night : R.drawable.wall_ocean_day)
                : (night ? R.drawable.wall_aurora_night : R.drawable.wall_aurora_day);
        bgWallpaper.setImageResource(wallRes);

        if (Build.VERSION.SDK_INT >= 23) {
            View decor = getWindow().getDecorView();
            int flags = decor.getSystemUiVisibility();
            if (night) {
                flags &= ~View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR;
            } else {
                flags |= View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR;
            }
            decor.setSystemUiVisibility(flags);
        }

        // Update header text colors
        tintTaggedTexts(rootFrame, night);

        // Rebuild mode pill
        modeToggle.removeAllViews();
        modeToggle.setBackground(glassCard(night, 20, 0.25f));
        String[] modes = {"Auto", "Day", "Night"};
        for (int i = 0; i < modes.length; i++) {
            final int idx = i;
            TextView btn = new TextView(this);
            btn.setText(modes[i]);
            btn.setTextSize(TypedValue.COMPLEX_UNIT_SP, 11);
            btn.setTypeface(themeMode == i ? Typeface.DEFAULT_BOLD : Typeface.DEFAULT);
            btn.setPadding(dp(10), dp(6), dp(10), dp(6));
            btn.setGravity(Gravity.CENTER);
            if (themeMode == i) {
                GradientDrawable active = new GradientDrawable();
                active.setCornerRadius(dp(16));
                active.setColor(night ? Color.argb(120, 56, 189, 248) : Color.argb(220, 2, 132, 199));
                btn.setBackground(active);
                btn.setTextColor(Color.WHITE);
            } else {
                btn.setTextColor(night ? Color.parseColor("#CBD5E1") : Color.parseColor("#334155"));
            }
            btn.setOnClickListener(v -> {
                themeMode = idx;
                maskedCache.clear();
                applyThemeChrome();
                renderCurrentTab();
            });
            modeToggle.addView(btn);
        }

        // Rebuild bottom nav tabs
        tabBar.removeAllViews();
        tabBar.setBackground(glassCard(night, 26, 0.5f));
        String[] tabs = {"Icons", "All Apps", "Walls", "Apply"};
        for (int i = 0; i < tabs.length; i++) {
            final int idx = i;
            TextView t = new TextView(this);
            t.setText(tabs[i]);
            t.setGravity(Gravity.CENTER);
            t.setPadding(dp(6), dp(11), dp(6), dp(11));
            t.setTextSize(TypedValue.COMPLEX_UNIT_SP, 13);
            t.setTypeface(currentTab == i ? Typeface.DEFAULT_BOLD : Typeface.DEFAULT);
            if (currentTab == i) {
                GradientDrawable pill = new GradientDrawable();
                pill.setCornerRadius(dp(20));
                pill.setColor(night ? Color.argb(95, 56, 189, 248) : Color.argb(40, 2, 132, 199));
                pill.setStroke(dp(1), night ? Color.argb(120, 125, 211, 252) : Color.argb(90, 2, 132, 199));
                t.setBackground(pill);
                t.setTextColor(night ? Color.WHITE : Color.parseColor("#0369A1"));
            } else {
                t.setTextColor(night ? Color.parseColor("#94A3B8") : Color.parseColor("#475569"));
            }
            t.setOnClickListener(v -> {
                currentTab = idx;
                applyThemeChrome();
                renderCurrentTab();
            });
            tabBar.addView(t, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        }
    }

    private void tintTaggedTexts(View v, boolean night) {
        if (v instanceof TextView) {
            Object tag = v.getTag();
            if ("text_primary".equals(tag)) {
                ((TextView) v).setTextColor(night ? Color.parseColor("#F8FAFC") : Color.parseColor("#0F172A"));
            } else if ("text_secondary".equals(tag)) {
                ((TextView) v).setTextColor(night ? Color.parseColor("#CBD5E1") : Color.parseColor("#334155"));
            }
        }
        if (v instanceof ViewGroup) {
            ViewGroup vg = (ViewGroup) v;
            for (int i = 0; i < vg.getChildCount(); i++) {
                tintTaggedTexts(vg.getChildAt(i), night);
            }
        }
    }

    private void renderCurrentTab() {
        contentHost.removeAllViews();
        boolean night = isNightActive();
        if (currentTab == 0) renderIconsTab(night);
        else if (currentTab == 1) renderAllAppsTab(night);
        else if (currentTab == 2) renderWallpapersTab(night);
        else renderApplyTab(night);
    }

    // ==================== TAB 1: CUSTOM LIQUID GLASS ICONS ====================
    private void renderIconsTab(boolean night) {
        EditText search = new EditText(this);
        search.setHint("Search 70 custom Liquid Glass icons...");
        search.setText(searchQuery);
        search.setSingleLine(true);
        search.setTextColor(night ? Color.WHITE : Color.parseColor("#0F172A"));
        search.setHintTextColor(night ? Color.parseColor("#94A3B8") : Color.parseColor("#64748B"));
        search.setPadding(dp(16), dp(11), dp(16), dp(11));
        search.setTextSize(TypedValue.COMPLEX_UNIT_SP, 14);
        search.setBackground(glassCard(night, 18, 0.25f));
        LinearLayout.LayoutParams slp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        slp.bottomMargin = dp(10);
        contentHost.addView(search, slp);

        GridView grid = new GridView(this);
        grid.setNumColumns(4);
        grid.setVerticalSpacing(dp(10));
        grid.setHorizontalSpacing(dp(8));
        grid.setPadding(dp(4), dp(4), dp(4), dp(8));
        grid.setClipToPadding(false);

        final List<String> filtered = new ArrayList<>();
        Runnable refreshFilter = () -> {
            filtered.clear();
            String q = searchQuery.toLowerCase(Locale.ROOT).trim();
            for (String n : ICON_NAMES) {
                if (q.isEmpty() || n.contains(q) || prettyName(n).toLowerCase(Locale.ROOT).contains(q)) {
                    filtered.add(n);
                }
            }
            ((BaseAdapter) grid.getAdapter()).notifyDataSetChanged();
        };

        grid.setAdapter(new BaseAdapter() {
            @Override public int getCount() { return filtered.size(); }
            @Override public Object getItem(int pos) { return filtered.get(pos); }
            @Override public long getItemId(int pos) { return pos; }
            @Override public View getView(int pos, View convertView, ViewGroup parent) {
                String name = filtered.get(pos);
                LinearLayout cell = new LinearLayout(MainActivity.this);
                cell.setOrientation(LinearLayout.VERTICAL);
                cell.setGravity(Gravity.CENTER_HORIZONTAL);
                cell.setPadding(dp(2), dp(4), dp(2), dp(4));

                ImageView iv = new ImageView(MainActivity.this);
                iv.setScaleType(ImageView.ScaleType.FIT_CENTER);
                iv.setImageDrawable(loadThemedDrawable(name, night));
                cell.addView(iv, new LinearLayout.LayoutParams(dp(64), dp(64)));

                TextView tv = new TextView(MainActivity.this);
                tv.setText(prettyName(name));
                tv.setSingleLine(true);
                tv.setTextSize(TypedValue.COMPLEX_UNIT_SP, 11);
                tv.setGravity(Gravity.CENTER);
                tv.setTextColor(night ? Color.parseColor("#E2E8F0") : Color.parseColor("#0F172A"));
                tv.setPadding(0, dp(3), 0, 0);
                cell.addView(tv);
                return cell;
            }
        });

        grid.setOnItemClickListener((p, v, pos, id) -> showIconCompareDialog(filtered.get(pos)));
        search.addTextChangedListener(new TextWatcher() {
            @Override public void beforeTextChanged(CharSequence s, int st, int c, int a) {}
            @Override public void onTextChanged(CharSequence s, int st, int b, int c) {
                searchQuery = s.toString();
                refreshFilter.run();
            }
            @Override public void afterTextChanged(Editable s) {}
        });

        refreshFilter.run();
        contentHost.addView(grid, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f));
    }

    private void showIconCompareDialog(String iconName) {
        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setGravity(Gravity.CENTER);
        row.setPadding(dp(18), dp(20), dp(18), dp(16));

        row.addView(buildPreviewTile("Day Glass", iconName, false));
        View spacer = new View(this);
        row.addView(spacer, new LinearLayout.LayoutParams(dp(14), 1));
        row.addView(buildPreviewTile("Night Glass", iconName, true));

        new AlertDialog.Builder(this)
                .setTitle(prettyName(iconName))
                .setView(row)
                .setPositiveButton("Close", null)
                .show();
    }

    private View buildPreviewTile(String caption, String iconName, boolean night) {
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setGravity(Gravity.CENTER);
        box.setPadding(dp(18), dp(18), dp(18), dp(14));
        GradientDrawable bg = new GradientDrawable();
        bg.setCornerRadius(dp(22));
        bg.setColor(night ? Color.parseColor("#0B1124") : Color.parseColor("#E6F2FF"));
        box.setBackground(bg);

        ImageView iv = new ImageView(this);
        iv.setImageDrawable(loadThemedDrawable(iconName, night));
        box.addView(iv, new LinearLayout.LayoutParams(dp(92), dp(92)));

        TextView label = new TextView(this);
        label.setText(caption);
        label.setPadding(0, dp(8), 0, 0);
        label.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12);
        label.setTextColor(night ? Color.WHITE : Color.parseColor("#0F172A"));
        box.addView(label);
        return box;
    }

    // ==================== TAB 2: ALL INSTALLED APPS (UNIVERSAL GLASS MASK) ====================
    private void renderAllAppsTab(boolean night) {
        LinearLayout infoBox = new LinearLayout(this);
        infoBox.setOrientation(LinearLayout.VERTICAL);
        infoBox.setPadding(dp(14), dp(10), dp(14), dp(10));
        infoBox.setBackground(glassCard(night, 16, 0.2f));
        TextView info = new TextView(this);
        info.setText("Preview of your installed apps in pure white Liquid Glass. Tap below to copy exact IDs of any unmapped apps on ColorOS.");
        info.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12);
        info.setTextColor(night ? Color.parseColor("#E2E8F0") : Color.parseColor("#1E293B"));
        infoBox.addView(info);

        Button copyBtn = createGlassButton("Copy Missing App IDs", true, night);
        copyBtn.setOnClickListener(v -> copyMissingAppsToClipboard());
        LinearLayout.LayoutParams blp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        blp.topMargin = dp(8);
        infoBox.addView(copyBtn, blp);

        LinearLayout.LayoutParams ilp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        ilp.bottomMargin = dp(10);
        contentHost.addView(infoBox, ilp);

        if (lastMaskedNight != night) {
            maskedCache.clear();
            lastMaskedNight = night;
        }

        GridView grid = new GridView(this);
        grid.setNumColumns(4);
        grid.setVerticalSpacing(dp(10));
        grid.setHorizontalSpacing(dp(8));
        grid.setClipToPadding(false);
        contentHost.addView(grid, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f));

        if (cachedPhoneApps == null) {
            TextView loading = new TextView(this);
            loading.setText("Scanning installed apps...");
            loading.setGravity(Gravity.CENTER);
            loading.setTextColor(night ? Color.WHITE : Color.parseColor("#0F172A"));
            contentHost.addView(loading, 1);

            new Thread(() -> {
                List<AppEntry> loaded = loadInstalledApps();
                uiHandler.post(() -> {
                    cachedPhoneApps = loaded;
                    if (currentTab == 1) renderCurrentTab();
                });
            }).start();
            return;
        }

        final Bitmap backBmp = loadThemedBitmap("glass_back", night);
        final Bitmap uponBmp = loadThemedBitmap("glass_upon", night);
        final Bitmap maskBmp = loadThemedBitmap("glass_mask", false);

        grid.setAdapter(new BaseAdapter() {
            @Override public int getCount() { return cachedPhoneApps.size(); }
            @Override public Object getItem(int pos) { return cachedPhoneApps.get(pos); }
            @Override public long getItemId(int pos) { return pos; }
            @Override public View getView(int pos, View convertView, ViewGroup parent) {
                AppEntry app = cachedPhoneApps.get(pos);
                LinearLayout cell = new LinearLayout(MainActivity.this);
                cell.setOrientation(LinearLayout.VERTICAL);
                cell.setGravity(Gravity.CENTER_HORIZONTAL);
                cell.setPadding(dp(2), dp(4), dp(2), dp(4));

                ImageView iv = new ImageView(MainActivity.this);
                if (app.customDrawableName != null) {
                    iv.setImageDrawable(loadThemedDrawable(app.customDrawableName, night));
                } else {
                    Bitmap b = maskedCache.get(app.pkg);
                    if (b == null && backBmp != null && uponBmp != null && maskBmp != null) {
                        b = composeGlassMaskedIcon(app.rawIcon, backBmp, maskBmp, uponBmp);
                        maskedCache.put(app.pkg, b);
                    }
                    if (b != null) iv.setImageBitmap(b);
                    else iv.setImageDrawable(app.rawIcon);
                }
                cell.addView(iv, new LinearLayout.LayoutParams(dp(64), dp(64)));

                TextView tv = new TextView(MainActivity.this);
                tv.setText(app.label);
                tv.setSingleLine(true);
                tv.setTextSize(TypedValue.COMPLEX_UNIT_SP, 11);
                tv.setGravity(Gravity.CENTER);
                tv.setTextColor(night ? Color.parseColor("#E2E8F0") : Color.parseColor("#0F172A"));
                tv.setPadding(0, dp(3), 0, 0);
                cell.addView(tv);
                return cell;
            }
        });
    }

    private Bitmap composeGlassMaskedIcon(Drawable appIcon, Bitmap back, Bitmap mask, Bitmap upon) {
        int size = 192;
        Bitmap out = Bitmap.createBitmap(size, size, Bitmap.Config.ARGB_8888);
        Canvas canvas = new Canvas(out);
        Paint p = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.FILTER_BITMAP_FLAG);
        RectF full = new RectF(0, 0, size, size);

        // 1. Ultra-transparent colorless Liquid Glass plate
        canvas.drawBitmap(back, null, full, p);

        // 2. Render scaled app icon into isolated layer, strip ALL color to pure luminous white
        Bitmap iconLayer = Bitmap.createBitmap(size, size, Bitmap.Config.ARGB_8888);
        Canvas ic = new Canvas(iconLayer);
        int pad = Math.round(size * 0.14f);
        appIcon.setBounds(pad, pad, size - pad, size - pad);
        appIcon.draw(ic);

        ColorMatrix mono = new ColorMatrix();
        mono.setSaturation(0f);
        // Lift luminance strongly so every unthemed app glyph reads as crisp pure white glass
        ColorMatrix lift = new ColorMatrix(new float[]{
                0.65f, 0, 0, 0, 95f,
                0, 0.65f, 0, 0, 95f,
                0, 0, 0.65f, 0, 95f,
                0, 0, 0, 0.96f, 0
        });
        mono.postConcat(lift);

        int saved = canvas.saveLayer(full, null);
        Paint monoPaint = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.FILTER_BITMAP_FLAG);
        monoPaint.setColorFilter(new ColorMatrixColorFilter(mono));
        canvas.drawBitmap(iconLayer, 0, 0, monoPaint);
        p.setXfermode(new PorterDuffXfermode(PorterDuff.Mode.DST_OUT));
        canvas.drawBitmap(mask, null, full, p);
        p.setXfermode(null);
        canvas.restoreToCount(saved);
        iconLayer.recycle();

        // 3. Pure white Fresnel rim & liquid specular overlay
        canvas.drawBitmap(upon, null, full, p);
        return out;
    }

    private List<AppEntry> loadInstalledApps() {
        PackageManager pm = getPackageManager();
        Intent mainIntent = new Intent(Intent.ACTION_MAIN, null);
        mainIntent.addCategory(Intent.CATEGORY_LAUNCHER);
        List<ResolveInfo> list = pm.queryIntentActivities(mainIntent, 0);
        Map<String, String> pkgMap = new HashMap<>();
        pkgMap.put("com.google.android.dialer", "phone");
        pkgMap.put("com.android.dialer", "phone");
        pkgMap.put("com.samsung.android.dialer", "phone");
        pkgMap.put("com.google.android.apps.messaging", "messages");
        pkgMap.put("com.samsung.android.messaging", "messages");
        pkgMap.put("com.google.android.contacts", "contacts");
        pkgMap.put("com.google.android.GoogleCamera", "camera");
        pkgMap.put("com.sec.android.app.camera", "camera");
        pkgMap.put("com.google.android.apps.photos", "photos");
        pkgMap.put("com.sec.android.gallery3d", "gallery");
        pkgMap.put("com.google.android.deskclock", "clock");
        pkgMap.put("com.google.android.calculator", "calculator");
        pkgMap.put("com.google.android.calendar", "calendar");
        pkgMap.put("com.android.settings", "settings");
        pkgMap.put("com.google.android.apps.nbu.files", "files");
        pkgMap.put("com.google.android.keep", "notes");
        pkgMap.put("com.android.chrome", "chrome");
        pkgMap.put("com.google.android.gm", "gmail");
        pkgMap.put("com.google.android.apps.maps", "maps");
        pkgMap.put("com.google.android.apps.docs", "drive");
        pkgMap.put("com.google.android.youtube", "youtube");
        pkgMap.put("com.google.android.apps.youtube.music", "yt_music");
        pkgMap.put("com.android.vending", "play_store");
        pkgMap.put("com.google.android.apps.nbu.paisa.user", "google_pay");
        pkgMap.put("com.whatsapp", "whatsapp");
        pkgMap.put("org.telegram.messenger", "telegram");
        pkgMap.put("com.instagram.android", "instagram");
        pkgMap.put("com.twitter.android", "twitter_x");
        pkgMap.put("com.reddit.frontpage", "reddit");
        pkgMap.put("com.discord", "discord");
        pkgMap.put("com.linkedin.android", "linkedin");
        pkgMap.put("com.snapchat.android", "snapchat");
        pkgMap.put("com.spotify.music", "spotify");
        pkgMap.put("com.netflix.mediaclient", "netflix");
        pkgMap.put("com.amazon.avod.thirdpartyclient", "prime_video");
        pkgMap.put("com.github.android", "github");
        pkgMap.put("in.amazon.mShop.android.shopping", "amazon");
        pkgMap.put("com.phonepe.app", "phonepe");
        pkgMap.put("net.one97.paytm", "paytm");
        pkgMap.put("com.ubercab", "uber");
        pkgMap.put("in.swiggy.android", "swiggy");
        pkgMap.put("com.application.zomato", "zomato");
        pkgMap.put("com.apple.android.music", "music");
        pkgMap.put("com.google.android.apps.docs.editors.docs", "google_docs");
        pkgMap.put("com.microsoft.emmx", "edge");
        pkgMap.put("com.google.android.googlequicksearchbox", "google_search");
        pkgMap.put("com.google.android.apps.bard", "gemini");
        pkgMap.put("com.openai.chatgpt", "chatgpt");
        pkgMap.put("com.google.android.apps.magazines", "google_news");
        pkgMap.put("com.finception.finshots.android", "finshots");
        pkgMap.put("com.adda247.app", "adda247");
        pkgMap.put("com.practicemock.practicemock", "practicemock");
        pkgMap.put("com.freejobalert", "freejobalert");
        pkgMap.put("com.etbfsi", "etbfsi");
        pkgMap.put("com.realme.link", "realme_link");
        pkgMap.put("com.jio.home", "jiohome");
        pkgMap.put("cris.icms.ntes", "ntes");
        pkgMap.put("org.cris.aikyam", "railone");
        pkgMap.put("com.whereismytrain.android", "where_is_my_train");
        pkgMap.put("com.rapido.passenger", "rapido");
        pkgMap.put("in.railradar.trainrunning", "railradar");
        pkgMap.put("com.goodairapp.app", "good_air");
        pkgMap.put("com.nuvio.app", "nuvio");
        pkgMap.put("com.bitchord.offlineplayer", "bitchord");
        pkgMap.put("com.sekwiro.bitchord", "bitchord");
        pkgMap.put("com.bitchord.mousiicsong", "bitchord");

        List<AppEntry> result = new ArrayList<>();
        for (ResolveInfo ri : list) {
            if (ri.activityInfo == null) continue;
            AppEntry e = new AppEntry();
            e.pkg = ri.activityInfo.packageName;
            e.activity = ri.activityInfo.name;
            if (e.pkg.equals(getPackageName())) continue;
            e.label = String.valueOf(ri.loadLabel(pm));
            e.rawIcon = ri.loadIcon(pm);
            e.customDrawableName = pkgMap.get(e.pkg);
            result.add(e);
        }
        Collections.sort(result, Comparator.comparing(a -> a.label.toLowerCase(Locale.ROOT)));
        return result;
    }

    private void copyMissingAppsToClipboard() {
        if (cachedPhoneApps == null) {
            Toast.makeText(this, "Still scanning apps...", Toast.LENGTH_SHORT).show();
            return;
        }
        StringBuilder sb = new StringBuilder();
        int missing = 0;
        for (AppEntry e : cachedPhoneApps) {
            if (e.customDrawableName == null) {
                sb.append(e.label).append(" | ").append(e.pkg).append("/").append(e.activity).append("\n");
                missing++;
            }
        }
        ClipboardManager cm = (ClipboardManager) getSystemService(CLIPBOARD_SERVICE);
        if (cm != null) {
            cm.setPrimaryClip(ClipData.newPlainText("Missing Liquid Glass Apps", sb.toString()));
        }
        Toast.makeText(this, "Copied " + missing + " unmapped app IDs to clipboard!", Toast.LENGTH_LONG).show();
    }

    // ==================== TAB 3: DAY/NIGHT WALLPAPERS & LIVE AUTO-SWITCH ====================
    private void renderWallpapersTab(boolean night) {
        ScrollView sv = new ScrollView(this);
        LinearLayout col = new LinearLayout(this);
        col.setOrientation(LinearLayout.VERTICAL);
        col.setPadding(0, 0, 0, dp(12));

        // Hero Auto Day/Night Live Wallpaper card
        LinearLayout liveCard = new LinearLayout(this);
        liveCard.setOrientation(LinearLayout.VERTICAL);
        liveCard.setPadding(dp(16), dp(16), dp(16), dp(16));
        liveCard.setBackground(glassCard(night, 22, 0.4f));

        TextView lt = new TextView(this);
        lt.setText("Auto Day/Night Live Wallpaper");
        lt.setTextSize(TypedValue.COMPLEX_UNIT_SP, 17);
        lt.setTypeface(Typeface.DEFAULT_BOLD);
        lt.setTextColor(night ? Color.WHITE : Color.parseColor("#0F172A"));
        liveCard.addView(lt);

        TextView ld = new TextView(this);
        ld.setText("Automatically flips between crystal Day and obsidian Night Liquid Glass wallpapers when your phone toggles Dark Mode — with silky parallax sheen.");
        ld.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12);
        ld.setPadding(0, dp(4), 0, dp(12));
        ld.setTextColor(night ? Color.parseColor("#CBD5E1") : Color.parseColor("#334155"));
        liveCard.addView(ld);

        Button liveBtn = createGlassButton("Set Auto Day/Night Live Wallpaper", true, night);
        liveBtn.setOnClickListener(v -> {
            try {
                Intent i = new Intent(WallpaperManager.ACTION_CHANGE_LIVE_WALLPAPER);
                i.putExtra(WallpaperManager.EXTRA_LIVE_WALLPAPER_COMPONENT,
                        new ComponentName(this, LiquidGlassWallpaperService.class));
                startActivity(i);
            } catch (Exception ex) {
                Toast.makeText(this, "Live wallpaper picker not available on this device.", Toast.LENGTH_SHORT).show();
            }
        });
        liveCard.addView(liveBtn);

        LinearLayout pairRow = new LinearLayout(this);
        pairRow.setOrientation(LinearLayout.HORIZONTAL);
        LinearLayout.LayoutParams prLp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        prLp.topMargin = dp(8);
        Button pAurora = createGlassButton("Use Aurora Pair", false, night);
        pAurora.setOnClickListener(v -> saveWallStyle("aurora"));
        Button pOcean = createGlassButton("Use Ocean Pair", false, night);
        pOcean.setOnClickListener(v -> saveWallStyle("ocean"));
        pairRow.addView(pAurora, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        View gap = new View(this);
        pairRow.addView(gap, new LinearLayout.LayoutParams(dp(8), 1));
        pairRow.addView(pOcean, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        liveCard.addView(pairRow, prLp);

        LinearLayout.LayoutParams lcLp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        lcLp.bottomMargin = dp(12);
        col.addView(liveCard, lcLp);

        // Static wallpaper cards
        Object[][] walls = {
                {"Liquid Aurora — Day", R.drawable.wall_aurora_day},
                {"Liquid Aurora — Night", R.drawable.wall_aurora_night},
                {"Crystal Ocean — Day", R.drawable.wall_ocean_day},
                {"Obsidian Ocean — Night", R.drawable.wall_ocean_night},
        };
        for (Object[] w : walls) {
            String name = (String) w[0];
            int resId = (Integer) w[1];
            col.addView(buildStaticWallpaperCard(name, resId, night));
        }

        sv.addView(col);
        contentHost.addView(sv, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f));
    }

    private void saveWallStyle(String style) {
        getSharedPreferences(LiquidGlassWallpaperService.PREFS, MODE_PRIVATE)
                .edit().putString(LiquidGlassWallpaperService.KEY_WALL_STYLE, style).apply();
        applyThemeChrome();
        Toast.makeText(this, "Switched Liquid Glass theme pair to " + style, Toast.LENGTH_SHORT).show();
    }

    private View buildStaticWallpaperCard(String name, int resId, boolean night) {
        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setPadding(dp(12), dp(12), dp(12), dp(12));
        card.setBackground(glassCard(night, 20, 0.3f));
        LinearLayout.LayoutParams clp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        clp.bottomMargin = dp(10);
        card.setLayoutParams(clp);

        ImageView preview = new ImageView(this);
        preview.setScaleType(ImageView.ScaleType.CENTER_CROP);
        preview.setImageResource(resId);
        card.addView(preview, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, dp(130)));

        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setGravity(Gravity.CENTER_VERTICAL);
        row.setPadding(dp(2), dp(10), dp(2), 0);

        TextView tv = new TextView(this);
        tv.setText(name);
        tv.setTextSize(TypedValue.COMPLEX_UNIT_SP, 14);
        tv.setTypeface(Typeface.DEFAULT_BOLD);
        tv.setTextColor(night ? Color.WHITE : Color.parseColor("#0F172A"));
        row.addView(tv, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));

        Button setBtn = createGlassButton("Set", true, night);
        setBtn.setOnClickListener(v -> applyStaticWallpaper(resId, name));
        row.addView(setBtn);
        card.addView(row);
        return card;
    }

    private void applyStaticWallpaper(int resId, String name) {
        new Thread(() -> {
            try {
                WallpaperManager wm = WallpaperManager.getInstance(this);
                Bitmap bmp = BitmapFactory.decodeResource(getResources(), resId);
                wm.setBitmap(bmp);
                uiHandler.post(() -> Toast.makeText(this, name + " applied!", Toast.LENGTH_SHORT).show());
            } catch (Exception ex) {
                uiHandler.post(() -> Toast.makeText(this, "Could not set wallpaper: " + ex.getMessage(), Toast.LENGTH_SHORT).show());
            }
        }).start();
    }

    // ==================== TAB 4: APPLY TO LAUNCHER ====================
    private void renderApplyTab(boolean night) {
        ScrollView sv = new ScrollView(this);
        LinearLayout col = new LinearLayout(this);
        col.setOrientation(LinearLayout.VERTICAL);

        // Quick guide card
        LinearLayout guide = new LinearLayout(this);
        guide.setOrientation(LinearLayout.VERTICAL);
        guide.setPadding(dp(16), dp(14), dp(16), dp(14));
        guide.setBackground(glassCard(night, 20, 0.35f));

        TextView gt = new TextView(this);
        gt.setText("Works With ALL Android Apps");
        gt.setTextSize(TypedValue.COMPLEX_UNIT_SP, 16);
        gt.setTypeface(Typeface.DEFAULT_BOLD);
        gt.setTextColor(night ? Color.WHITE : Color.parseColor("#0F172A"));
        guide.addView(gt);

        TextView gb = new TextView(this);
        gb.setText("• Nova / Lawnchair / Niagara / Smart / Action / Hyperion: Open launcher settings → Icon Pack → select Liquid Glass.\n"
                + "• Samsung One UI: Open Good Lock → Theme Park → Icon → Create New → Iconpack → Liquid Glass.\n"
                + "• OnePlus / OxygenOS / Nothing OS: Home settings → Icons → Liquid Glass.\n"
                + "• Day/Night auto-switch: Toggle Dark Mode on your phone; launchers that re-read icon packs will switch Day & Night glass automatically!");
        gb.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12);
        gb.setPadding(0, dp(6), 0, 0);
        gb.setLineSpacing(dp(2), 1.0f);
        gb.setTextColor(night ? Color.parseColor("#CBD5E1") : Color.parseColor("#334155"));
        guide.addView(gb);

        LinearLayout.LayoutParams glp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        glp.bottomMargin = dp(12);
        col.addView(guide, glp);

        PackageManager pm = getPackageManager();
        for (String[] l : LAUNCHERS) {
            String lName = l[0];
            String lPkg = l[1];
            boolean installed = false;
            try {
                pm.getPackageInfo(lPkg, 0);
                installed = true;
            } catch (PackageManager.NameNotFoundException ignored) {}

            LinearLayout card = new LinearLayout(this);
            card.setOrientation(LinearLayout.HORIZONTAL);
            card.setGravity(Gravity.CENTER_VERTICAL);
            card.setPadding(dp(16), dp(12), dp(12), dp(12));
            card.setBackground(glassCard(night, 18, installed ? 0.45f : 0.12f));
            LinearLayout.LayoutParams clp = new LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
            clp.bottomMargin = dp(8);
            card.setLayoutParams(clp);

            LinearLayout tx = new LinearLayout(this);
            tx.setOrientation(LinearLayout.VERTICAL);
            TextView nt = new TextView(this);
            nt.setText(lName);
            nt.setTextSize(TypedValue.COMPLEX_UNIT_SP, 14);
            nt.setTypeface(Typeface.DEFAULT_BOLD);
            nt.setTextColor(night ? Color.WHITE : Color.parseColor("#0F172A"));
            tx.addView(nt);

            TextView st = new TextView(this);
            st.setText(installed ? "Installed — tap to open" : "Not installed");
            st.setTextSize(TypedValue.COMPLEX_UNIT_SP, 11);
            st.setTextColor(installed
                    ? (night ? Color.parseColor("#7DD3FC") : Color.parseColor("#0284C7"))
                    : (night ? Color.parseColor("#94A3B8") : Color.parseColor("#64748B")));
            tx.addView(st);
            card.addView(tx, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));

            if (installed) {
                Button btn = createGlassButton("Open", true, night);
                btn.setOnClickListener(v -> {
                    Intent launch = pm.getLaunchIntentForPackage(lPkg);
                    if (launch != null) startActivity(launch);
                });
                card.addView(btn);
            }
            col.addView(card);
        }

        sv.addView(col);
        contentHost.addView(sv, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f));
    }

    private Button createGlassButton(String text, boolean primary, boolean night) {
        Button b = new Button(this);
        b.setText(text);
        b.setAllCaps(false);
        b.setTextSize(TypedValue.COMPLEX_UNIT_SP, 13);
        b.setPadding(dp(14), dp(8), dp(14), dp(8));
        GradientDrawable bg = new GradientDrawable();
        bg.setCornerRadius(dp(14));
        if (primary) {
            bg.setColor(night ? Color.argb(190, 14, 165, 233) : Color.argb(230, 2, 132, 199));
            b.setTextColor(Color.WHITE);
        } else {
            bg.setColor(night ? Color.argb(90, 255, 255, 255) : Color.argb(160, 255, 255, 255));
            bg.setStroke(dp(1), night ? Color.argb(90, 186, 230, 253) : Color.argb(180, 2, 132, 199));
            b.setTextColor(night ? Color.WHITE : Color.parseColor("#0F172A"));
        }
        b.setBackground(bg);
        return b;
    }
}
