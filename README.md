# Divine Melodies - Django Backend

A modern, production-ready Django REST Framework backend for Divine Melodies music streaming, studio production, and mobile application.

---

## Features & Capabilities

1. **Admin Customization**:
   - **App Logo & Branding**: Modify logo, favicon, site name, tagline, contact info, and social links via Django Admin (`/admin/branding/appbranding/`).
   - **Home Screen Top Section**: Change hero headline, subtitle, hero banner image, and select which song is featured on the home top (e.g. *Sacred Resonance*) via `/admin/home/homescreenconfig/`.
   - **Trending Toggle**: Songs have an explicit `is_trending` boolean (True/False). Setting it to `True` marks the song as trending in the API (`?trending=true`) for the frontend Trending section.
   - **Albums & Songs Relationship**: Multiple songs can be assigned to one album (with track ordering). Easily managed via inline song table in the Album admin.
   - **Artists, Albums & Songs**: One artist can have multiple albums and songs. Songs support multiple artist associations and roles (Singer, Composer, Producer, etc.).
2. **Security Controls**:
   - **HTTPS / HSTS**: Pre-configured HSTS headers, secure cookies, and SSL redirect in production.
   - **Rate Limiting & Throttling**: Anon rate throttling (120 req/min) & user rate throttling (1000 req/min).
   - **CORS**: Configurable allowed origins (`django-cors-headers`) for web and mobile dev clients.
   - **API Key**: `X-API-Key` authentication via master key or database-backed client tokens.
   - **Input Validation**: Strict DRF serializer validation on all fields, slugs, and file types.
   - **Pagination**: All list endpoints return standardized pagination: `count`, `total_pages`, `current_page`, `page_size`, `next`, `previous`, and `results`.

---

## Quick Start

### 1. Activate Virtual Environment
```bash
cd backend
source venv/bin/activate
```

### 2. Run Database Migrations (already applied)
```bash
python manage.py migrate
```

### 3. Seed Initial Divine Melodies Catalog Data
```bash
python manage.py seed_catalog
```
*Creates initial branding, artists (Aria Vox, Satyam, Priya Sharma, Meera Devi), albums (Ethereal Echoes, Sufi Horizons, Sacred Mantras), trending songs (Sacred Resonance, Noor-e-Ilahi, Vedic Dawn), Home Top Section config, default API Key, and admin superuser:*
- **Username**: `admin`
- **Password**: `admin123`
- **API Key**: `dm-secret-key-prod-2026-divinemelodies-secure-master-key`

### 4. Start Development Server
```bash
python manage.py runserver 0.0.0.0:8000
```
- **Admin Portal**: [http://localhost:8000/admin/](http://localhost:8000/admin/)
- **API Base**: [http://localhost:8000/api/](http://localhost:8000/api/)

---

## API Endpoints Reference

All list endpoints are paginated and accept `?page=X` and `?page_size=Y`. You can authenticate requests by sending header `X-API-Key: dm-secret-key-prod-2026-divinemelodies-secure-master-key`.

### Branding
- `GET /api/branding/`: Active logo, favicon, tagline, contact details, and social links.

### Home Top Section
- `GET /api/home/`: Hero banner image, title, subtitle, and full detail of the featured top song (e.g. Sacred Resonance).

### Songs & Trending
- `GET /api/songs/`: Paginated song catalog.
  - `GET /api/songs/?trending=true`: **Only returns songs where `is_trending=True`** (used directly by frontend Trending carousel).
  - `GET /api/songs/?featured=true`: Featured songs.
  - `GET /api/songs/?album=ethereal-echoes`: Songs in a specific album.
  - `GET /api/songs/?artist=aria-vox`: Songs by a specific artist.
  - `GET /api/songs/?search=resonance`: Full-text search across title, artist display, and album.
- `GET /api/songs/<slug>/`: Detailed song metadata with synchronized lyrics and audio URL.

### Albums
- `GET /api/albums/`: Paginated album catalog with track counts.
- `GET /api/albums/<slug>/`: Album detail with complete ordered tracklist.

### Artists
- `GET /api/artists/`: Paginated artist roster with roles and follower counts.
- `GET /api/artists/<slug>/`: Artist profile with discography count.

---

## Running Automated Tests
```bash
python manage.py test config
```
Runs 9 comprehensive unit and integration tests covering:
- Branding API
- Home Top Section & Featured Song
- Songs Pagination
- Trending flag filtering (`?trending=true` vs `?trending=false`)
- Multi-song albums
- Artist roster
- API Key Authentication
- Security Headers
