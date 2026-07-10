# VB Quick Menu (Speed Dial)

تطبيق سطح مكتب خفيف يعمل على **ويندوز 10 / 11** لتنظيم اختصاراتك (روابط ويب + برامج مثبتة على الجهاز) داخل مجموعات ("قروبات") قابلة للتخصيص.

A lightweight **Windows 10 / 11 desktop app** that organises your favourite websites and installed applications into custom groups (a personal "Speed Dial").

---

## المزايا  •  Features

- 🗂️ **قروبات (Groups)** — أنشئ مجموعات بأسماء وأيقونات مستقلة، وبدّل بينها من الشريط العلوي.
- 🔗 **روابط الويب + التطبيقات** — كل عنصر إما رابط `URL` أو مسار تطبيق `.exe / batch / file`.
- 🖼️ **خلفية مخصصة لكل قروب** — 10 ألوان جاهزة أو صورة من جهازك.
- 🖼️ **أيقونات تلقائية** — Favicon من الويب أو استخراج الأيقونة من ملف EXE، مع إمكانية اختيار صورة يدوياً.
- ✏️ **تعديل / حذف** كامل للروابط والقروبات (لا يمكن حذف قروب فيه روابط — احمِ نفسك من الخطأ).
- 💾 **حفظ محلي دائم** — البيانات في `%APPDATA%\VBQuickMenu\data.json`، تبقى بعد إعادة التشغيل.
- 🔒 **بدون تسجيل دخول، بدون إنترنت** — التطبيق يعمل كلياً على جهازك (الإنترنت مطلوب فقط لجلب أيقونة favicon اختيارياً).
- 🎨 **واجهة داكنة أنيقة** مع لمسات ذهبية دافئة.

---

## متطلبات التشغيل  •  Requirements

- Windows 10 (1809+) أو Windows 11 — 64-bit.
- لتشغيل الكود من المصدر: Python 3.10 أو أحدث + `pip`.
- لبناء EXE: PyInstaller (يُثبَّت تلقائياً من `requirements.txt`).
- لبناء ملف Installer: [Inno Setup 6](https://jrsoftware.org/isdl.php) *(اختياري)*.

---

## تشغيل التطبيق من المصدر  •  Run from source

```bat
git clone <this-repo> vb_quick_menu
cd vb_quick_menu

python -m venv .venv
.venv\Scripts\activate.bat

pip install -r requirements.txt
python main.py
```

يعمل على Linux/macOS للتطوير فقط (مع استثناء ميزة استخراج أيقونات EXE التي تحتاج Windows).

---

## بناء EXE على ويندوز  •  Build EXE on Windows

نصّ جاهز يتكفّل بكل شيء:

```bat
build_tools\build_windows.bat
```

يقوم بـ:
1. إنشاء بيئة افتراضية داخل `.venv/`.
2. تثبيت جميع المكتبات.
3. توليد أيقونة التطبيق `resources/icons/app.ico`.
4. توليد ملف `dist\VBQuickMenu.exe` (ملف واحد — Portable).

**تشغيل يدوي للـ PyInstaller** إن رغبت:

```bat
pyinstaller build_tools\vbquickmenu.spec --clean --noconfirm
```

للحصول على **بناء مجلد** بدلاً من ملف واحد (بدء أسرع، حجم أكبر) عدّل الثابت `ONEFILE = False` في `build_tools/vbquickmenu.spec`.

---

## بناء ملف تثبيت (Setup Wizard)  •  Build Installer

بعد بناء EXE:

```bat
iscc build_tools\installer.iss
```

يُنتج ملف `dist_installer\VBQuickMenu-Setup-1.0.0.exe` جاهز للتوزيع (يدعم اللغتين العربية والإنجليزية أثناء التثبيت، وينشئ اختصار سطح مكتب واختصار قائمة "ابدأ").

> 💡 بيانات المستخدم في `%APPDATA%\VBQuickMenu` **لا تُحذف** عند إلغاء التثبيت.
> لتغيير هذا السلوك عدّل قسم `[UninstallDelete]` في `installer.iss`.

---

## 🚀 بناء تلقائي بدون تنصيب شيء (GitHub Actions)

المشروع فيه workflow جاهز في `.github/workflows/build-windows.yml`. عند رفع الكود إلى GitHub سيقوم GitHub تلقائياً بـ:

1. تشغيل الاختبارات الذاتية.
2. بناء `VBQuickMenu.exe` على ويندوز حقيقي (windows-latest runner).
3. بناء ملف التثبيت `VBQuickMenu-Setup-1.0.0.exe` عبر Inno Setup.
4. رفعهما كـ **Artifacts** في تبويب Actions (تنزلهما بضغطة).
5. عند دفع tag يبدأ بـ `v` (مثل `v1.0.0`) يقوم بإنشاء **Release** ويرفق الملفات فيه.

خطوات الاستخدام:

```bash
# من داخل مجلد /app :
git init && git add . && git commit -m "VB Quick Menu MVP"
git remote add origin https://github.com/<username>/<repo>.git
git push -u origin main

# (اختياري) لإصدار رسمي مع Release:
git tag v1.0.0 && git push --tags
```

ثم افتح صفحة المستودع → **Actions** → اختر آخر تشغيل → نزّل الـ Artifacts.

---

## مواقع البيانات  •  Data locations

| المنصة        | المسار                                    |
| ------------ | -------------------------------------- |
| Windows      | `%APPDATA%\VBQuickMenu\`               |
| Linux (dev)  | `~/.config/VBQuickMenu/`               |
| macOS (dev)  | `~/Library/Application Support/VBQuickMenu/` |

المحتوى:
- `data.json` — القروبات والروابط.
- `icons/` — نسخ الأيقونات المحفوظة.
- `backgrounds/` — نسخ صور الخلفيات.

---

## هيكل المشروع  •  Project structure

```
vb_quick_menu/
├── main.py                       # نقطة الدخول
├── requirements.txt
├── smoke_test.py                 # اختبار ذاتي بدون شاشة
├── screenshot_test.py            # التقاط لقطات للتصميم
├── app/
│   ├── main_window.py            # النافذة الرئيسية + شريط القروبات
│   ├── group_page.py             # صفحة القروب + بطاقات الروابط
│   ├── dialogs.py                # نوافذ إضافة/تعديل رابط أو قروب
│   ├── storage.py                # قراءة/كتابة JSON في AppData
│   ├── utils.py                  # جلب favicon، استخراج أيقونات EXE
│   └── styles.py                 # الـ QSS و ألوان التصميم
├── resources/
│   └── icons/
│       ├── app.png
│       └── app.ico
├── build_tools/
│   ├── vbquickmenu.spec          # PyInstaller
│   ├── installer.iss             # Inno Setup
│   ├── build_windows.bat         # نصّ بناء EXE
│   └── make_icon.py              # مولّد الأيقونة
└── dist_examples/                # لقطات شاشة توضيحية
```

---

## اختبارات ذاتية  •  Self-tests

```bash
python smoke_test.py     # تحقق من الحفظ/التحميل/التعديل/الحذف
python screenshot_test.py  # ينشئ لقطات في dist_examples/
```

---

## الاستخدام السريع  •  Quick usage

1. شغّل التطبيق. سترى قروباً افتراضياً باسم **Favorites**.
2. اضغط **+ New Group** لإضافة قروب جديد (اختر الاسم واللون/الخلفية).
3. داخل القروب اضغط **+ Add Link** ثم اختر:
   - **Website (URL)** — الصق الرابط.
   - **Application** — استخدم زر **Browse…** لاختيار `.exe` أو أي ملف.
4. زر **Auto-fetch** يجلب أيقونة الرابط تلقائياً.
5. **نقر يسار** على أي بطاقة يفتح الرابط/التطبيق.
6. **نقر يمين** يعطيك خيارات "Edit / Delete".
7. استخدم أزرار ▲ / ▼ في أعلى الصفحة للتنقل السريع بين الروابط.

كل شيء يُحفظ فوراً — التطبيق آمن حتى لو أغلقت النافذة فجأة.

---

## الترخيص  •  License

هذا مشروع شخصي مفتوح. استخدمه وعدّله كما تشاء.
