# 🌿 EcoRoute — Aqlli Chiqindi Yig'ish Monitoring Tizimi

**Real-vaqt rejimida shahar chiqindi konteynerlarini kuzatish, transport vositalarini boshqarish va optimal yo'nalishlarni avtomatik rejalashtirish platformasi.**

---

## 📋 Loyiha Haqida

**EcoRoute** — bu zamonaviy shahar infratuzilmasida chiqindi yig'ish jarayonini raqamlashtirish va optimallashtirish uchun yaratilgan veb-platforma. Tizim real-vaqt rejimida konteynerlarning to'lganlik darajasini kuzatadi, yig'ish mashinalari harakatini jonli xaritada ko'rsatadi va OSRM (Open Source Routing Machine) yordamida ko'cha yo'llari bo'ylab eng optimal marshrutni avtomatik hisoblaydi.

### 🎯 Asosiy Maqsad
Shahardagi chiqindi yig'ish operatsiyalarini markazlashtirilgan holda monitoring qilish, yonilg'i sarfini kamaytirish va aholining sanitariya sharoitini yaxshilash.

---

## 👤 Muallif

| Ma'lumot | Qiymat |
|----------|--------|
| **Loyiha nomi** | EcoRoute: Waste Collection Tracker |
| **Ishlab chiquvchi** | Dilmurod |
| **Texnologiya** | Python / Django Full-Stack |
| **Versiya** | 1.0.0 |
| **Sanasi** | 2026-yil, may |

---

## ⚙️ Texnik Ma'lumotlar

### Arxitektura

```
┌─────────────────────────────────────────────────┐
│                   FRONTEND                       │
│  Leaflet.js (Xarita) + Glassmorphism UI          │
│  WebSocket Client + AJAX API Calls               │
├─────────────────────────────────────────────────┤
│                   BACKEND                        │
│  Django 6.0.5 + Django Channels (ASGI/Daphne)    │
│  REST API + WebSocket Consumer                   │
├─────────────────────────────────────────────────┤
│                  MA'LUMOTLAR                      │
│  SQLite3 (Development) / PostgreSQL (Production) │
│  OSRM API (Yo'nalish hisoblash)                  │
│  Redis (Production WebSocket layer)              │
└─────────────────────────────────────────────────┘
```

### Texnologiyalar Steki

| Qatlam | Texnologiya | Vazifasi |
|--------|-------------|----------|
| **Backend Framework** | Django 6.0.5 | Asosiy server, ORM, autentifikatsiya |
| **ASGI Server** | Daphne 4.2.1 | Asinxron HTTP va WebSocket qo'llab-quvvatlash |
| **WebSocket** | Django Channels | Real-vaqt ma'lumot uzatish (xarita yangilanishlari) |
| **Autentifikatsiya** | django-allauth | Google OAuth2 SSO integratsiyasi |
| **Telegram Login** | Telegram Widget API | Telegram orqali tizimga kirish |
| **Xarita** | Leaflet.js 1.9.4 | Interaktiv xarita vizualizatsiyasi |
| **Yo'nalish** | OSRM API | Ko'cha yo'llari bo'ylab real marshrut hisoblash |
| **UI Dizayn** | Tailwind CSS + Glassmorphism | Premium dark-mode interfeys |
| **Ma'lumotlar bazasi** | SQLite3 / PostgreSQL | Ma'lumotlarni saqlash |

---

## 🚀 Tizim Vazifalari va Imkoniyatlari

### 1. 📊 Real-Vaqt Dashboard (Boshqaruv Paneli)
- Barcha konteynerlar va mashinalarning **jonli xaritada** ko'rsatilishi
- Konteyner to'lganlik darajasini **animatsiyali progress bar** orqali kuzatish
- Mashinalar holatini **rang kodlangan badge** orqali aniqlash (Faol / Nofaol)
- GeoJSON qatlam orqali xizmat ko'rsatish hududlarining vizualizatsiyasi

### 2. 🗑️ Konteyner Monitoring
- Har bir konteynerning GPS koordinatalari, nomi va to'lganlik foizi
- Holat bo'yicha avtomatik rang o'zgarishi:
  - 🟢 **Yashil** (0–40%) — Bo'sh
  - 🟡 **Sariq** (40–75%) — Yarim to'lgan
  - 🔴 **Qizil** (75–100%) — To'lgan / Toshib ketgan
- WebSocket orqali **real-vaqt yangilanish** (sahifani yangilamasdan)

### 3. 🚛 Mashina Boshqaruvi
- Yangi mashina qo'shish (raqam, haydovchi ismi, telefon)
- **Boradigan manzillarni tanlash** — konteynerlar ro'yxatidan checkbox orqali
- Mashina qo'shilishi bilanoq xaritada **marker va marshrut darhol chiziladi**
- Haydovchi holati real-vaqtda yangilanadi

### 4. 🗺️ OSRM Intelligent Routing (Aqlli Yo'nalish)
- Tanlangan konteynerlar ketma-ketligi bo'yicha **optimal marshrut** hisoblash
- **OSRM API** orqali haqiqiy ko'cha yo'llari bo'ylab yo'nalish chizish
- Markaziy stansiyadan chiqish → konteynerlarni aylanish → markazga qaytish
- Agar OSRM ishlamasa, **fallback** sifatida to'g'ri chiziqli marshrut

### 5. 🔄 Simulyatsiya Tizimi
- Konteynerlarning to'lganligini simulyatsiya qilish (tasodifiy foiz oshishi)
- Mashinalarning marshrut bo'ylab harakatlanishini simulyatsiya qilish
- WebSocket orqali barcha o'zgarishlar **avtomatik broadcast** qilinadi

### 6. 🔐 Autentifikatsiya va Xavfsizlik
- **Email/Parol** orqali standart ro'yxatdan o'tish va kirish
- **Google OAuth2 SSO** (django-allauth orqali)
- **Telegram Widget** orqali tezkor kirish
- HMAC-SHA256 imzo tekshiruvi (Telegram)
- CSRF himoyasi barcha formalar uchun
- Parol kuchlilik indikatori (Strength Bar)

### 7. 🎨 Premium UI/UX Dizayn
- **Glassmorphism** estetikasi (backdrop-filter, blur, shaffof qatlamlar)
- **Dark Mode** — ko'zga qulay qorong'u tema
- Neon yashil va moviy gradient ranglar palatrasi
- Micro-animatsiyalar (hover, focus, progress bar, badge o'zgarishlari)
- Responsive dizayn (mobil va desktop moslashgan)

---

## 📁 Loyiha Tuzilishi

```
lakeshin/
├── core/                    # Django asosiy sozlamalar
│   ├── settings.py          # Konfiguratsiya (DB, Channels, Allauth)
│   ├── urls.py              # Asosiy URL yo'naltirgich
│   ├── asgi.py              # ASGI server konfiguratsiyasi
│   └── wsgi.py              # WSGI server konfiguratsiyasi
├── tracker/                 # Asosiy ilova
│   ├── models.py            # Truck, Container, Route, Profile modellari
│   ├── views.py             # API va sahifa ko'rinishlari
│   ├── consumers.py         # WebSocket Consumer (real-vaqt)
│   ├── routing.py           # WebSocket URL marshrutlash
│   ├── admin.py             # Django Admin paneli sozlamalari
│   ├── urls.py              # Ilova ichki URL'lari
│   └── management/
│       └── commands/
│           └── seed_data.py # Boshlang'ich demo ma'lumotlar
├── templates/
│   └── tracker/
│       ├── base.html        # Asosiy shablon (navbar, footer)
│       ├── dashboard.html   # Bosh sahifa (xarita + sidebar)
│       ├── login.html       # Kirish sahifasi
│       ├── signup.html      # Ro'yxatdan o'tish
│       └── password_reset*  # Parol tiklash sahifalari
├── static/                  # Statik fayllar (CSS, JS, rasmlar)
├── requirements.txt         # Python kutubxonalar ro'yxati
├── Procfile                 # Render/Heroku deploy konfiguratsiyasi
├── runtime.txt              # Python versiyasi
├── db.sqlite3               # SQLite ma'lumotlar bazasi
└── manage.py                # Django boshqaruv skripti
```

---

## 🛠️ O'rnatish va Ishga Tushirish

### 1. Muhitni sozlash
```bash
# Virtual muhit yaratish
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS/Linux

# Kutubxonalarni o'rnatish
pip install -r requirements.txt
```

### 2. Muhit o'zgaruvchilarini sozlash
`.env.example` faylini `.env` ga nusxalab, quyidagi qiymatlarni to'ldiring:
```env
SECRET_KEY=sizning-maxfiy-kalitingiz
DEBUG=True
TELEGRAM_BOT_TOKEN=bot-token
TELEGRAM_BOT_USERNAME=bot-username
GOOGLE_CLIENT_ID=google-oauth-client-id
GOOGLE_CLIENT_SECRET=google-oauth-secret
```

### 3. Ma'lumotlar bazasini tayyorlash
```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_data     # Demo ma'lumotlar
```

### 4. Serverni ishga tushirish
```bash
python manage.py runserver
# Brauzerda: http://localhost:8000/
# Admin panel: http://localhost:8000/admin/
```

---

## 📡 API Endpointlar

| Endpoint | Metod | Vazifasi |
|----------|-------|----------|
| `/` | GET | Bosh sahifa (Dashboard + Xarita) |
| `/login/` | GET/POST | Tizimga kirish |
| `/signup/` | GET/POST | Ro'yxatdan o'tish |
| `/logout/` | GET | Tizimdan chiqish |
| `/api/map-data/` | GET | Barcha konteyner, mashina va yo'nalish ma'lumotlari (JSON) |
| `/api/add-truck/` | POST | Yangi mashina qo'shish + OSRM marshrut yaratish |
| `/api/trigger-simulation/` | POST | Simulyatsiya ishga tushirish |
| `/telegram/callback/` | GET | Telegram login callback |
| `/admin/` | GET | Django Admin boshqaruv paneli |
| `ws://host/ws/map/` | WebSocket | Real-vaqt xarita yangilanishlari |

---

## 🔮 Kelajakdagi Rejalar

- [ ] Redis asosidagi WebSocket qatlami (production uchun)
- [ ] Celery task queue (og'ir hisoblashlarni fonga o'tkazish)
- [ ] Mobil ilova (React Native / Flutter)
- [ ] SMS xabarnoma tizimi (konteyner to'lganda)
- [ ] AI asosidagi to'lganlik bashorati
- [ ] Statistika va hisobotlar sahifasi (grafik va diagrammalar)

---

## 📄 Litsenziya

Bu loyiha ta'lim maqsadlarida ishlab chiqilgan.

---

> **EcoRoute** — Shahrimizni toza saqlash uchun texnologiyalar kuchi! 🌱
