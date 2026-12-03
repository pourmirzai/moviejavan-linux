<p align="center">
  <img src="packaging/icons/hicolor/256x256/apps/moviejavan.png" width="112" alt="نشان مووی جوان">
</p>

<h1 align="center">مووی جوان برای لینوکس</h1>

<p align="center">
  <strong>پورت غیررسمی اپلیکیشن مووی جوان برای دسکتاپ لینوکس</strong><br>
  ساخته‌شده با Python، GTK و WebKitGTK
</p>

<p align="center">
  <a href="https://moviejavan.com/">سایت رسمی</a> ·
  <a href="https://github.com/pourmirzai/moviejavan-linux/releases/latest">دانلود آخرین نسخه</a> ·
  <a href="https://github.com/pourmirzai/moviejavan-linux/issues">گزارش مشکل</a>
</p>

<p align="center">
  <img alt="مجوز: MIT" src="https://img.shields.io/badge/license-MIT-blue.svg">
  <img alt="پلتفرم: Linux" src="https://img.shields.io/badge/platform-Linux-lightgrey.svg">
  <img alt="نسخه" src="https://img.shields.io/badge/version-1.0.0-orange.svg">
</p>

> **این پروژه رسمی نیست.** این یک پورت غیررسمی و متن‌باز است که توسط جامعه ساخته شده و هیچ ارتباطی با تیم مووی جوان ندارد. «مووی جوان»، نام، نشان و محتوای آن متعلق به صاحبانشان است. این برنامه فقط وب‌اپلیکیشن رسمی سرویس را در یک پنجرهٔ بومی لینوکس نمایش می‌دهد و هیچ‌کدام از سازوکارهای ورود، اشتراک، پرداخت یا محدودیت دستگاه را دور نمی‌زند. برای استفاده به حساب کاربری معتبر و رعایت قوانین سرویس نیاز دارید.

## دربارهٔ پروژه

نسخهٔ ویندوزی مووی جوان در واقع یک پوستهٔ مرورگر است: صفحهٔ وب رسمی سرویس را نمایش می‌دهد و لینک‌های ویژهٔ `dlink.html?type=vlc|idm` را به VLC یا دانلودمنیجر می‌سپارد.

این پروژه همان رفتار را با اجزای بومی لینوکس بازسازی می‌کند:

- وب‌اپلیکیشن رسمی داخل **WebKitGTK** اجرا می‌شود؛ ورود، مرور، جست‌وجو و کتابخانه همان چیزی است که در سایت می‌بینید.
- لینک‌های پخش به **VLC** (یا پخش‌کنندهٔ دلخواه) فرستاده می‌شوند و عنوان فیلم به‌عنوان متادیتا تنظیم می‌شود.
- لینک‌های دانلود مستقیم در `~/Downloads/MovieJavan` ذخیره می‌شوند.
- نشست ورود در یک پروفایل محلی WebKit نگه داشته می‌شود، پس هر بار لازم نیست دوباره وارد شوید.

## امکانات

- نمایش کامل وب‌اپ رسمی سرویس در پنجرهٔ بومی GTK
- پخش در VLC با عنوان فیلم؛ پشتیبانی از VLC (نصب عادی یا Flatpak)، mpv، gst-play و xdg-open
- دانلود مستقیم با نام‌گذاری امن و جلوگیری از بازنویسی فایل‌های موجود
- حفظ ورود بین اجراها
- بدون تله‌متری و بدون خواندن رمز عبور یا کوکی‌ها
- بستهٔ `.deb` آماده برای اوبونتو/دبیان

## نصب

### ۱) بستهٔ آمادهٔ `.deb` (اوبونتو / دبیان)

آخرین بسته را از [صفحهٔ Releases](https://github.com/pourmirzai/moviejavan-linux/releases/latest) دانلود کنید، سپس:

```sh
sudo apt install ./moviejavan_1.0.0_all.deb
```

`apt` وابستگی‌های لازم را از مخازن توزیع نصب می‌کند. برای بهترین تجربهٔ پخش، VLC را هم نصب کنید:

```sh
sudo apt install vlc
```

بعد از نصب، برنامه با نام **مووی جوان** در منوی برنامه‌ها ظاهر می‌شود یا با دستور `moviejavan` اجرا می‌شود.

### ۲) ساخت از سورس

پیش‌نیازها: Python 3.10 یا جدیدتر، GTK 3 و WebKitGTK 4.1.

**اوبونتو / دبیان:**

```sh
sudo apt install python3 python3-gi gir1.2-gtk-3.0 gir1.2-webkit2-4.1 git vlc
```

**فدورا:**

```sh
sudo dnf install python3 python3-gobject gtk3 webkit2gtk4.1 git vlc
```

**آرچ:**

```sh
sudo pacman -S python python-gobject gtk3 webkit2gtk-4.1 git vlc
```

سپس:

```sh
git clone https://github.com/pourmirzai/moviejavan-linux.git
cd moviejavan-linux
./run.sh
```

برای ساخت بستهٔ `.deb` (نیازمند `dpkg-deb`):

```sh
./packaging/build-deb.sh
sudo apt install ./dist/moviejavan_1.0.0_all.deb
```

## استفاده

| کار | روش |
|---|---|
| ورود، مرور، جست‌وجو | مثل وب‌سایت از خود برنامه استفاده کنید |
| پخش فیلم | روی لینک پخش کلیک کنید؛ VLC باز می‌شود |
| دانلود | روی لینک دانلود کلیک کنید؛ فایل در `~/Downloads/MovieJavan` ذخیره می‌شود |
| انتخاب پخش‌کنندهٔ دیگر | `MOVIEJAVAN_PLAYER=/usr/bin/mpv ./run.sh` |
| پاک‌کردن ورود | `rm -rf ~/.local/share/moviejavan/webkit` |

اگر VLC نصب نباشد، برنامه به‌ترتیب سراغ mpv، gst-play و xdg-open می‌رود و یک هشدار نمایش می‌دهد.

## نحوهٔ کار

```
WebKitGTK  ──  وب‌اپ رسمی سرویس (ورود ماندگار)
    │
    │  رهگیری ناوبری dlink.html?type=vlc|idm&pid=...
    ▼
moviejavan/dlink.py    بررسی میزبان مجاز + رمزگشایی Base64
    ├─ type=vlc → moviejavan/player.py    → VLC / mpv / gst-play
    └─ type=idm → moviejavan/downloads.py → ~/Downloads/MovieJavan
```

فقط نشانی‌هایی پذیرفته می‌شوند که میزبانشان با دامنه‌های CDN شناخته‌شدهٔ سرویس مطابقت داشته باشد. هر لینک دیگر نادیده گرفته می‌شود؛ همین قاعده برای تغییر مسیر هنگام دانلود هم اعمال می‌شود.

## حریم خصوصی و امنیت

- رمز عبور، کوکی‌ها و نشانی‌های امضاشدهٔ رسانه توسط این برنامه خوانده، ثبت یا جایی ارسال نمی‌شوند.
- ورود فقط در پروفایل محلی WebKit (`~/.local/share/moviejavan/webkit`) ذخیره می‌شود و همان‌جا می‌ماند.
- برنامه هیچ تله‌متری یا گزارش‌گیری ندارد.
- ارتباط برنامه محدود به خود سرویس و CDNهای همان سرویس است.
- پخش‌کننده بدون واسطهٔ شل و با لیست آرگومان اجرا می‌شود.

## توسعه

```sh
python3 -m unittest discover -s tests   # تست‌های واحد (آفلاین و سریع)
./packaging/build-deb.sh                # اجرای تست‌ها و ساخت بستهٔ .deb
```

ساختار پروژه:

```
moviejavan/        پوستهٔ برنامه (app، dlink، player، downloads)
tests/             تست‌های واحد
packaging/         اسکریپت ساخت .deb، فایل desktop و آیکون‌ها
```

## مجوز و علامت تجاری

کد این پروژه تحت [مجوز MIT](LICENSE) منتشر می‌شود.

«مووی جوان»، نام، نشان و محتوای سرویس متعلق به صاحبان آن است و این پروژه هیچ ادعایی نسبت به آن‌ها ندارد. این پروژه نه وابسته به مووی جوان است و نه مورد تأیید آن. اگر از سرویس استفاده می‌کنید، قوانین و شرایط خود سرویس بر شما حاکم است.
