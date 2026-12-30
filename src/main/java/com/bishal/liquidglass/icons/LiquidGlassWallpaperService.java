package com.bishal.liquidglass.icons;

import android.content.SharedPreferences;
import android.content.res.Configuration;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.LinearGradient;
import android.graphics.Paint;
import android.graphics.Rect;
import android.graphics.RectF;
import android.graphics.Shader;
import android.os.Handler;
import android.os.Looper;
import android.service.wallpaper.WallpaperService;
import android.view.SurfaceHolder;

/**
 * Live Wallpaper that automatically switches between crystal Day and obsidian Night
 * Liquid Glass wallpapers whenever the phone changes between Light and Dark mode,
 * with subtle parallax scrolling and soft floating specular light sheen.
 */
public class LiquidGlassWallpaperService extends WallpaperService {

    public static final String PREFS = "liquid_glass_prefs";
    public static final String KEY_WALL_STYLE = "wall_style"; // "aurora" or "ocean"

    @Override
    public Engine onCreateEngine() {
        return new LiquidGlassEngine();
    }

    private class LiquidGlassEngine extends Engine {
        private final Handler handler = new Handler(Looper.getMainLooper());
        private final Paint bmpPaint = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.FILTER_BITMAP_FLAG);
        private final Paint sheenPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
        private Bitmap cachedBmp;
        private int cachedResId = 0;
        private float xOffset = 0.5f;
        private boolean visible = false;
        private long startTime = System.currentTimeMillis();

        private final Runnable drawTask = new Runnable() {
            @Override
            public void run() {
                drawFrame();
                if (visible) {
                    handler.postDelayed(this, 66); // ~15 fps ambient sheen — battery friendly
                }
            }
        };

        @Override
        public void onVisibilityChanged(boolean visible) {
            this.visible = visible;
            if (visible) {
                startTime = System.currentTimeMillis();
                handler.removeCallbacks(drawTask);
                handler.post(drawTask);
            } else {
                handler.removeCallbacks(drawTask);
            }
        }

        @Override
        public void onOffsetsChanged(float xOffset, float yOffset, float xOffsetStep,
                                     float yOffsetStep, int xPixelOffset, int yPixelOffset) {
            this.xOffset = xOffset;
            if (visible) drawFrame();
        }

        @Override
        public void onSurfaceDestroyed(SurfaceHolder holder) {
            visible = false;
            handler.removeCallbacks(drawTask);
            if (cachedBmp != null && !cachedBmp.isRecycled()) {
                cachedBmp.recycle();
                cachedBmp = null;
                cachedResId = 0;
            }
            super.onSurfaceDestroyed(holder);
        }

        private int targetWallpaperRes() {
            int nightMode = getResources().getConfiguration().uiMode & Configuration.UI_MODE_NIGHT_MASK;
            boolean isNight = nightMode == Configuration.UI_MODE_NIGHT_YES;
            SharedPreferences prefs = getSharedPreferences(PREFS, MODE_PRIVATE);
            String style = prefs.getString(KEY_WALL_STYLE, "aurora");
            if ("ocean".equals(style)) {
                return isNight ? R.drawable.wall_ocean_night : R.drawable.wall_ocean_day;
            }
            return isNight ? R.drawable.wall_aurora_night : R.drawable.wall_aurora_day;
        }

        private void ensureBitmap() {
            int resId = targetWallpaperRes();
            if (resId != cachedResId || cachedBmp == null || cachedBmp.isRecycled()) {
                if (cachedBmp != null && !cachedBmp.isRecycled()) {
                    cachedBmp.recycle();
                }
                BitmapFactory.Options opts = new BitmapFactory.Options();
                opts.inPreferredConfig = Bitmap.Config.ARGB_8888;
                cachedBmp = BitmapFactory.decodeResource(getResources(), resId, opts);
                cachedResId = resId;
            }
        }

        private void drawFrame() {
            SurfaceHolder holder = getSurfaceHolder();
            Canvas canvas = null;
            try {
                canvas = holder.lockCanvas();
                if (canvas == null) return;
                ensureBitmap();
                int cw = canvas.getWidth();
                int ch = canvas.getHeight();
                if (cachedBmp == null) {
                    canvas.drawColor(Color.parseColor("#090D1F"));
                    return;
                }

                // Cover crop with subtle horizontal parallax
                float bw = cachedBmp.getWidth();
                float bh = cachedBmp.getHeight();
                float scale = Math.max(cw / bw, ch / bh) * 1.06f;
                float drawW = bw * scale;
                float drawH = bh * scale;
                float extraX = drawW - cw;
                float extraY = drawH - ch;
                float left = -extraX * xOffset;
                float top = -extraY * 0.5f;
                Rect src = new Rect(0, 0, cachedBmp.getWidth(), cachedBmp.getHeight());
                RectF dst = new RectF(left, top, left + drawW, top + drawH);
                canvas.drawBitmap(cachedBmp, src, dst, bmpPaint);

                // Subtle moving liquid-glass caustic sheen
                float t = ((System.currentTimeMillis() - startTime) % 14000L) / 14000f;
                float wave = (float) Math.sin(t * Math.PI * 2.0);
                boolean isNight = (getResources().getConfiguration().uiMode & Configuration.UI_MODE_NIGHT_MASK)
                        == Configuration.UI_MODE_NIGHT_YES;
                int peakAlpha = isNight ? 20 : 34;
                float sx = cw * (0.2f + 0.6f * (wave * 0.5f + 0.5f));
                LinearGradient grad = new LinearGradient(
                        sx - cw * 0.4f, 0, sx + cw * 0.4f, ch,
                        new int[]{
                                Color.argb(0, 255, 255, 255),
                                Color.argb(peakAlpha, 224, 242, 254),
                                Color.argb(0, 255, 255, 255)
                        },
                        new float[]{0f, 0.5f, 1f},
                        Shader.TileMode.CLAMP
                );
                sheenPaint.setShader(grad);
                canvas.drawRect(0, 0, cw, ch, sheenPaint);
            } catch (Throwable ignored) {
            } finally {
                if (canvas != null) {
                    try {
                        holder.unlockCanvasAndPost(canvas);
                    } catch (Throwable ignored) {
                    }
                }
            }
        }
    }
}
