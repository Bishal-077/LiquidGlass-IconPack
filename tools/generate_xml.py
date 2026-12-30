#!/usr/bin/env python3
"""Generate universal launcher XML mappings (appfilter, drawable, icon_pack, theme_resources)."""
from pathlib import Path

ROOT = Path("/home/antigravity/LiquidGlassIconPack")
XML_DIR = ROOT / "src" / "main" / "res" / "xml"
VALUES_DIR = ROOT / "src" / "main" / "res" / "values"
ASSETS_DIR = ROOT / "src" / "main" / "assets"
for d in (XML_DIR, VALUES_DIR, ASSETS_DIR):
    d.mkdir(parents=True, exist_ok=True)

# (component, drawable) — multi-OEM coverage so icons match Pixel, Samsung, OnePlus, Xiaomi, Nothing, Moto, etc.
MAPPINGS = [
    # Phone / Dialer
    ("com.google.android.dialer/com.google.android.dialer.extensions.GoogleDialtactsActivity", "phone"),
    ("com.google.android.dialer/com.android.dialer.main.impl.MainActivity", "phone"),
    ("com.android.dialer/com.android.dialer.DialtactsActivity", "phone"),
    ("com.android.dialer/com.android.dialer.main.impl.MainActivity", "phone"),
    ("com.samsung.android.dialer/com.samsung.android.dialer.DialtactsActivity", "phone"),
    ("com.oneplus.dialer/com.oneplus.dialer.OpDialtactsActivity", "phone"),
    ("com.android.contacts/com.android.contacts.activities.TwelveKeyDialer", "phone"),
    ("com.miui.contacts/com.miui.contacts.activities.DialtactsActivity", "phone"),
    ("com.coloros.dialer/com.coloros.dialer.MainActivity", "phone"),
    ("com.oplus.dialer/com.oplus.dialer.MainActivity", "phone"),
    ("com.sh.smart.caller/com.android.dialer.main.impl.MainActivity", "phone"),
    # Messages / SMS
    ("com.google.android.apps.messaging/com.google.android.apps.messaging.ui.ConversationListActivity", "messages"),
    ("com.google.android.apps.messaging/com.google.android.apps.messaging.main.MainActivity", "messages"),
    ("com.samsung.android.messaging/com.android.mms.ui.ConversationComposer", "messages"),
    ("com.android.mms/com.android.mms.ui.MmsTabActivity", "messages"),
    ("com.android.mms/com.android.mms.ui.ConversationList", "messages"),
    ("com.oneplus.mms/com.android.mms.ui.ConversationList", "messages"),
    ("com.coloros.mms/com.android.mms.ui.ConversationList", "messages"),
    # Contacts
    ("com.google.android.contacts/com.android.contacts.activities.PeopleActivity", "contacts"),
    ("com.android.contacts/com.android.contacts.activities.PeopleActivity", "contacts"),
    ("com.samsung.android.app.contacts/com.samsung.android.contacts.contactslist.PeopleActivity", "contacts"),
    ("com.oneplus.contacts/com.oneplus.contacts.activities.PeopleActivity", "contacts"),
    ("com.coloros.contacts/com.android.contacts.activities.PeopleActivity", "contacts"),
    # Camera
    ("com.google.android.GoogleCamera/com.android.camera.CameraLauncher", "camera"),
    ("com.android.camera/com.android.camera.Camera", "camera"),
    ("com.android.camera2/com.android.camera.CameraLauncher", "camera"),
    ("com.sec.android.app.camera/com.sec.android.app.camera.Camera", "camera"),
    ("com.oneplus.camera/com.oneplus.camera.OPCameraActivity", "camera"),
    ("com.oplus.camera/com.oplus.camera.Camera", "camera"),
    ("com.nothing.camera/com.nothing.camera.activity.CameraActivity", "camera"),
    ("com.motorola.camera3/com.motorola.camera.Camera", "camera"),
    ("com.xiaomi.camera/com.android.camera.Camera", "camera"),
    # Gallery & Photos
    ("com.google.android.apps.photos/com.google.android.apps.photos.home.HomeActivity", "photos"),
    ("com.google.android.apps.photosgo/com.google.android.apps.photosgo.home.HomeActivity", "gallery"),
    ("com.sec.android.gallery3d/com.samsung.android.gallery.app.activity.GalleryActivity", "gallery"),
    ("com.oneplus.gallery/com.oneplus.gallery.OPGalleryActivity", "gallery"),
    ("com.coloros.gallery3d/com.coloros.gallery3d.app.MainActivity", "gallery"),
    ("com.miui.gallery/com.miui.gallery.activity.HomePageActivity", "gallery"),
    ("com.nothing.gallery/com.nothing.gallery.MainActivity", "gallery"),
    ("com.android.gallery3d/com.android.gallery3d.app.GalleryActivity", "gallery"),
    ("com.simplemobiletools.gallery.pro/com.simplemobiletools.gallery.pro.activities.MainActivity", "gallery"),
    # Clock
    ("com.google.android.deskclock/com.android.deskclock.DeskClock", "clock"),
    ("com.android.deskclock/com.android.deskclock.DeskClock", "clock"),
    ("com.sec.android.app.clockpackage/com.sec.android.app.clockpackage.ClockPackage", "clock"),
    ("com.oneplus.deskclock/com.oneplus.deskclock.DeskClock", "clock"),
    ("com.coloros.alarmclock/com.coloros.alarmclock.AlarmClock", "clock"),
    # Calculator
    ("com.google.android.calculator/com.android.calculator2.Calculator", "calculator"),
    ("com.android.calculator2/com.android.calculator2.Calculator", "calculator"),
    ("com.sec.android.app.popupcalculator/com.sec.android.app.popupcalculator.Calculator", "calculator"),
    ("com.oneplus.calculator/com.oneplus.calculator.Calculator", "calculator"),
    ("com.miui.calculator/com.miui.calculator.cal.CalculatorActivity", "calculator"),
    ("com.coloros.calculator/com.android.calculator2.Calculator", "calculator"),
    # Calendar
    ("com.google.android.calendar/com.android.calendar.AllInOneActivity", "calendar"),
    ("com.google.android.calendar/com.google.android.calendar.AllInOneCalendarActivity", "calendar"),
    ("com.samsung.android.calendar/com.samsung.android.app.calendar.activity.MainActivity", "calendar"),
    ("com.android.calendar/com.android.calendar.AllInOneActivity", "calendar"),
    ("com.oneplus.calendar/com.android.calendar.AllInOneActivity", "calendar"),
    ("com.xiaomi.calendar/com.android.calendar.homepage.AllInOneActivity", "calendar"),
    # Settings
    ("com.android.settings/com.android.settings.Settings", "settings"),
    ("com.samsung.android.settings/com.android.settings.Settings", "settings"),
    # Files
    ("com.google.android.apps.nbu.files/com.google.android.apps.nbu.files.home.HomeActivity", "files"),
    ("com.google.android.documentsui/com.android.documentsui.files.FilesActivity", "files"),
    ("com.android.documentsui/com.android.documentsui.files.FilesActivity", "files"),
    ("com.sec.android.app.myfiles/com.sec.android.app.myfiles.external.ui.MainActivity", "files"),
    ("com.oneplus.filemanager/com.oneplus.filemanager.HomePageActivity", "files"),
    ("com.coloros.filemanager/com.coloros.filemanager.main.FileManagerActivity", "files"),
    ("com.mi.android.globalFileexplorer/com.android.fileexplorer.FileExplorerTabActivity", "files"),
    # Weather
    ("com.google.android.apps.weather/com.google.android.apps.weather.MainActivity", "weather"),
    ("com.sec.android.daemonapp/com.samsung.android.weather.app.common.SplashActivity", "weather"),
    ("net.oneplus.weather/net.oneplus.weather.app.MainActivity", "weather"),
    ("com.miui.weather2/com.miui.weather2.ActivityWeatherMain", "weather"),
    ("com.nothing.weather/com.nothing.weather.MainActivity", "weather"),
    ("com.coloros.weather2/com.coloros.weather.main.view.WeatherMainActivity", "weather"),
    # Notes
    ("com.google.android.keep/com.google.android.keep.activities.BrowseActivity", "notes"),
    ("com.samsung.android.app.notes/com.samsung.android.app.notes.memolist.MemoListActivity", "notes"),
    ("com.oneplus.note/com.nearme.note.main.MainActivity", "notes"),
    ("com.miui.notes/com.miui.notes.ui.NotesListActivity", "notes"),
    ("com.coloros.note/com.nearme.note.main.MainActivity", "notes"),
    ("md.obsidian/md.obsidian.MainActivity", "notes"),
    ("notion.id/notion.local.id.MainActivity", "notes"),
    # Music / Audio / Recorder / Compass / Torch
    ("com.samsung.android.app.music.chn/com.sec.android.app.music.common.activity.MusicMainActivity", "music"),
    ("com.sec.android.app.music/com.sec.android.app.music.common.activity.MusicMainActivity", "music"),
    ("com.miui.player/com.miui.player.ui.MusicBrowserActivity", "music"),
    ("com.oppo.music/com.oppo.music.MainListActivity", "music"),
    ("org.videolan.vlc/org.videolan.vlc.StartActivity", "music"),
    ("com.google.android.apps.recorder/com.google.android.apps.recorder.ui.recordings.MainActivity", "recorder"),
    ("com.sec.android.app.voicenote/com.sec.android.app.voicenote.main.VNMainActivity", "recorder"),
    ("com.oneplus.soundrecorder/com.oneplus.soundrecorder.SoundRecorder", "recorder"),
    ("com.android.soundrecorder/com.android.soundrecorder.SoundRecorder", "recorder"),
    ("com.nothing.soundrecorder/com.nothing.soundrecorder.MainActivity", "recorder"),
    ("com.miui.compass/com.miui.compass.CompassActivity", "compass"),
    ("com.coloros.compass2/com.coloros.compass.flat.FlatCompass", "compass"),
    ("com.sec.android.app.compass/com.sec.android.app.compass.CompassActivity", "compass"),
    ("com.oneplus.opbackup/com.oneplus.torch.TorchActivity", "torch"),
    ("com.devuni.flashlight/com.devuni.flashlight.MainActivity", "torch"),
    # Google Suite
    ("com.android.chrome/com.google.android.apps.chrome.Main", "chrome"),
    ("com.chrome.beta/com.google.android.apps.chrome.Main", "chrome"),
    ("com.chrome.dev/com.google.android.apps.chrome.Main", "chrome"),
    ("com.google.android.gm/com.google.android.gm.ConversationListActivityGmail", "gmail"),
    ("com.google.android.apps.maps/com.google.android.maps.MapsActivity", "maps"),
    ("com.google.android.apps.docs/com.google.android.apps.docs.app.NewMainProxyActivity", "drive"),
    ("com.google.android.youtube/com.google.android.youtube.app.honeycomb.Shell$HomeActivity", "youtube"),
    ("app.revanced.android.youtube/com.google.android.youtube.app.honeycomb.Shell$HomeActivity", "youtube"),
    ("com.google.android.apps.youtube.music/com.google.android.apps.youtube.music.activities.MusicActivity", "yt_music"),
    ("com.android.vending/com.android.vending.AssetBrowserActivity", "play_store"),
    ("com.google.android.apps.nbu.paisa.user/com.google.android.apps.nbu.paisa.user.launcher.LauncherActivity", "google_pay"),
    ("com.google.android.apps.walletnfcrel/com.google.commerce.tapandpay.android.cardlist.CardListActivity", "wallet"),
    ("com.samsung.android.spay/com.samsung.android.spay.ui.SpayMainActivity", "wallet"),
    # Social & Messaging
    ("com.whatsapp/com.whatsapp.Main", "whatsapp"),
    ("com.whatsapp.w4b/com.whatsapp.Main", "whatsapp"),
    ("org.telegram.messenger/org.telegram.messenger.DefaultIcon", "telegram"),
    ("org.telegram.messenger.web/org.telegram.messenger.DefaultIcon", "telegram"),
    ("org.thunderdog.challegram/org.thunderdog.challegram.MainActivity", "telegram"),
    ("com.instagram.android/com.instagram.android.activity.MainTabActivity", "instagram"),
    ("com.twitter.android/com.twitter.android.StartActivity", "twitter_x"),
    ("com.twitter.android/com.twitter.android.LoginActivity", "twitter_x"),
    ("com.reddit.frontpage/com.reddit.frontpage.StartActivity", "reddit"),
    ("com.reddit.frontpage/launcher.default", "reddit"),
    ("com.discord/com.discord.main.MainDefault", "discord"),
    ("com.linkedin.android/com.linkedin.android.authenticator.LaunchActivity", "linkedin"),
    ("com.snapchat.android/com.snapchat.android.LandingPageActivity", "snapchat"),
    # Media, Dev, Shopping, Payments & Delivery
    ("com.spotify.music/com.spotify.music.MainActivity", "spotify"),
    ("com.netflix.mediaclient/com.netflix.mediaclient.ui.launch.UIWebViewActivity", "netflix"),
    ("com.amazon.avod.thirdpartyclient/com.amazon.avod.thirdpartyclient.LauncherActivity", "prime_video"),
    ("com.github.android/com.github.android.main.MainActivity", "github"),
    ("in.amazon.mShop.android.shopping/com.amazon.mShop.home.HomeActivity", "amazon"),
    ("com.amazon.mShop.android.shopping/com.amazon.mShop.home.HomeActivity", "amazon"),
    ("com.phonepe.app/com.phonepe.app.launch.LauncherActivity", "phonepe"),
    ("net.one97.paytm/net.one97.paytm.landingpage.activity.AJRMainActivity", "paytm"),
    ("com.ubercab/com.ubercab.presidio.app.core.root.RootActivity", "uber"),
    ("in.swiggy.android/in.swiggy.android.activities.HomeActivity", "swiggy"),
    ("com.application.zomato/com.application.zomato.activities.HomeActivity", "zomato"),
    ("com.application.zomato/com.application.zomato.ordering.home.HomeActivity", "zomato"),
    # === v4.0.0: User's ColorOS apps + Apple Music ===
    ("com.apple.android.music/com.apple.android.music.common.SplashActivity", "music"),
    ("com.apple.android.music/com.apple.android.music.playback.MainActivity", "music"),
    ("com.apple.android.music/com.apple.android.music.home.MainActivity", "music"),
    ("com.google.android.apps.docs.editors.docs/com.google.android.apps.docs.app.NewMainProxyActivity", "google_docs"),
    ("com.google.android.apps.docs.editors.docs/com.google.android.apps.docs.editors.docs.DocumentListActivity", "google_docs"),
    ("com.microsoft.emmx/com.microsoft.ruby.Main", "edge"),
    ("com.microsoft.emmx/com.microsoft.emmx.MainActivity", "edge"),
    ("com.google.android.googlequicksearchbox/com.google.android.googlequicksearchbox.SearchActivity", "google_search"),
    ("com.google.android.googlequicksearchbox/com.google.android.googlequicksearchbox.GoogleAppImplicitMainUrlHandlerGateway", "google_search"),
    ("com.google.android.apps.bard/com.google.android.apps.bard.shellapp.BardEntryPointActivity", "gemini"),
    ("com.google.android.apps.bard/com.google.android.apps.bard.MainActivity", "gemini"),
    ("com.openai.chatgpt/com.openai.chatgpt.MainActivity", "chatgpt"),
    ("com.google.android.apps.magazines/com.google.apps.dots.android.app.activity.CurrentsStartActivity", "google_news"),
    ("com.google.android.apps.magazines/com.google.android.apps.magazines.HomeActivity", "google_news"),
    ("com.finception.finshots.android/com.finception.finshots.android.MainActivity", "finshots"),
    ("com.finception.finshots.android/com.finception.finshots.android.SplashActivity", "finshots"),
    ("com.adda247.app/com.adda247.app.MainActivity", "adda247"),
    ("com.adda247.app/com.adda247.app.SplashActivity", "adda247"),
    ("com.adda247.app/com.adda247.app.activity.SplashActivity", "adda247"),
    ("com.practicemock.practicemock/com.practicemock.practicemock.MainActivity", "practicemock"),
    ("com.practicemock.practicemock/com.practicemock.practicemock.SplashActivity", "practicemock"),
    ("com.freejobalert/com.freejobalert.MainActivity", "freejobalert"),
    ("com.freejobalert/com.freejobalert.SplashActivity", "freejobalert"),
    ("com.etbfsi/com.etbfsi.MainActivity", "etbfsi"),
    ("com.etbfsi/com.etbfsi.SplashActivity", "etbfsi"),
    ("com.realme.link/com.realme.link.MainActivity", "realme_link"),
    ("com.realme.link/com.realme.link.home.MainActivity", "realme_link"),
    ("com.realme.link/com.realme.link.splash.SplashActivity", "realme_link"),
    ("com.jio.home/com.jio.home.MainActivity", "jiohome"),
    ("com.jio.home/com.jio.home.SplashActivity", "jiohome"),
    ("com.jio.home/com.jio.home.ui.splash.SplashActivity", "jiohome"),
    ("cris.icms.ntes/cris.icms.ntes.MainActivity", "ntes"),
    ("cris.icms.ntes/cris.icms.ntes.SplashActivity", "ntes"),
    ("org.cris.aikyam/org.cris.aikyam.MainActivity", "railone"),
    ("org.cris.aikyam/org.cris.aikyam.SplashActivity", "railone"),
    ("com.whereismytrain.android/com.whereismytrain.view.activities.HomeActivity", "where_is_my_train"),
    ("com.whereismytrain.android/com.whereismytrain.android.MainActivity", "where_is_my_train"),
    ("com.rapido.passenger/com.rapido.passenger.DefaultAlias", "rapido"),
    ("com.rapido.passenger/com.rapido.passenger.MainActivity", "rapido"),
    ("com.rapido.passenger/com.rapido.passenger.splash.SplashActivity", "rapido"),
    ("in.railradar.trainrunning/in.railradar.trainrunning.MainActivity", "railradar"),
    ("com.goodairapp.app/com.goodairapp.app.MainActivity", "good_air"),
    ("com.nuvio.app/com.nuvio.app.MainActivity", "nuvio"),
    ("com.bitchord.offlineplayer/com.bitchord.offlineplayer.MainActivity", "bitchord"),
    ("com.sekwiro.bitchord/com.sekwiro.bitchord.MainActivity", "bitchord"),
    ("com.bitchord.mousiicsong/com.bitchord.mousiicsong.MainActivity", "bitchord"),
    ("com.wordwebsoftware.android.wordweb/com.wordwebsoftware.android.wordweb.MainActivity", "english_dict"),
    ("livio.pack.lang.en_US/livio.pack.lang.en_US.Dictionary", "english_dict"),
    ("com.merriamwebster/com.merriamwebster.MainActivity", "english_dict"),
]

CATEGORIES = {
    "System & Essentials": [
        "phone", "messages", "contacts", "camera", "gallery", "photos", "clock",
        "calculator", "calendar", "settings", "files", "weather", "notes", "music",
        "recorder", "compass", "torch"
    ],
    "Google, AI & Cloud": [
        "chrome", "edge", "google_search", "gemini", "chatgpt", "gmail", "google_docs",
        "google_news", "maps", "drive", "youtube", "yt_music", "play_store",
        "google_pay", "wallet"
    ],
    "Social & Chat": [
        "whatsapp", "telegram", "instagram", "twitter_x", "reddit", "discord",
        "linkedin", "snapchat"
    ],
    "Media, Study & Daily": [
        "spotify", "netflix", "prime_video", "github", "amazon", "phonepe",
        "paytm", "uber", "rapido", "swiggy", "zomato", "ntes", "railone",
        "where_is_my_train", "railradar", "railvista", "finshots", "adda247",
        "practicemock", "freejobalert", "english_dict", "etbfsi", "realme_link",
        "jiohome", "thoughts", "quotes_app", "good_air", "skipii", "nuvio", "bitchord"
    ],
}

ALL_ICONS = [name for items in CATEGORIES.values() for name in items]

# 1. appfilter.xml — NO iconback/iconmask/iconupon border box around unthemed apps (ColorOS-clean!)
af_lines = [
    '<?xml version="1.0" encoding="utf-8"?>',
    '<resources>',
    '    <!-- Clean borderless fallback for ColorOS & all Android launchers -->',
    '    <scale factor="1.0" />',
    '',
    '    <!-- Custom Clear Liquid Glass App Mappings -->',
]
for comp, drw in MAPPINGS:
    af_lines.append(f'    <item component="ComponentInfo{{{comp}}}" drawable="{drw}" />')
af_lines.append('</resources>')
af_xml = "\n".join(af_lines) + "\n"
(XML_DIR / "appfilter.xml").write_text(af_xml, encoding="utf-8")
(ASSETS_DIR / "appfilter.xml").write_text(af_xml, encoding="utf-8")

# 2. drawable.xml
dr_lines = ['<?xml version="1.0" encoding="utf-8"?>', '<resources>', '    <version>4</version>']
for cat, items in CATEGORIES.items():
    cat_xml = cat.replace("&", "&amp;")
    dr_lines.append(f'    <category title="{cat_xml}" />')
    for it in items:
        dr_lines.append(f'    <item drawable="{it}" />')
dr_lines.append('</resources>')
dr_xml = "\n".join(dr_lines) + "\n"
(XML_DIR / "drawable.xml").write_text(dr_xml, encoding="utf-8")
(ASSETS_DIR / "drawable.xml").write_text(dr_xml, encoding="utf-8")

# 3. icon_pack.xml (string arrays)
ip_lines = ['<?xml version="1.0" encoding="utf-8"?>', '<resources>',
            '    <string-array name="icon_pack" translatable="false">']
for it in ALL_ICONS:
    ip_lines.append(f'        <item>{it}</item>')
ip_lines += [
    '    </string-array>',
    '    <string-array name="wallpapers" translatable="false">',
    '        <item>wall_aurora_day</item>',
    '        <item>wall_aurora_night</item>',
    '        <item>wall_ocean_day</item>',
    '        <item>wall_ocean_night</item>',
    '    </string-array>',
    '</resources>'
]
(VALUES_DIR / "icon_pack.xml").write_text("\n".join(ip_lines) + "\n", encoding="utf-8")

# 4. theme_resources.xml (broad launcher compat)
tr_lines = ['<?xml version="1.0" encoding="utf-8"?>', '<Theme version="4">',
            '    <Label value="Liquid Glass" />',
            '    <Wallpaper image="wall_aurora_night" />',
            '    <LockScreenWallpaper image="wall_aurora_day" />',
            '    <ThemePreview image="wall_aurora_night" />',
            '    <Scale factor="1.0" />']
for comp, drw in MAPPINGS:
    tr_lines.append(f'    <AppIcon name="{comp}" image="{drw}" />')
tr_lines.append('</Theme>')
tr_xml = "\n".join(tr_lines) + "\n"
(XML_DIR / "theme_resources.xml").write_text(tr_xml, encoding="utf-8")
(ASSETS_DIR / "theme_resources.xml").write_text(tr_xml, encoding="utf-8")

print(f"Generated XML configs: {len(MAPPINGS)} component mappings, {len(ALL_ICONS)} icons")
