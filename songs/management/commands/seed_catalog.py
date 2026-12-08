import os
import secrets
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from branding.models import AppBranding
from api_management.models import APIKey
from artists.models import Artist, ArtistRole
from albums.models import Album
from songs.models import Genre, Song, SongArtist
from home.models import HomeScreenConfig

class Command(BaseCommand):
    help = 'Seeds initial Divine Melodies catalog, branding, artists, albums, songs, and admin'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.NOTICE("Seeding Divine Melodies database..."))

        # 1. Superuser
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@divinemelodies.com',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            # Never seed a well-known password. Use SEED_ADMIN_PASSWORD or a random one.
            password = os.getenv('SEED_ADMIN_PASSWORD') or secrets.token_urlsafe(16)
            admin_user.set_password(password)
            admin_user.save()
            if os.getenv('SEED_ADMIN_PASSWORD'):
                self.stdout.write(self.style.SUCCESS("Created admin user 'admin' with SEED_ADMIN_PASSWORD."))
            else:
                self.stdout.write(self.style.SUCCESS(f"Created admin user 'admin' with generated password: {password}"))
                self.stdout.write(self.style.WARNING("Store it now; it will not be shown again."))

        # 2. API Key
        api_key, _ = APIKey.objects.get_or_create(
            name="Divine Melodies Mobile & Web Client",
            defaults={
                'key': 'dm-secret-key-prod-2026-divinemelodies-secure-master-key',
                'is_active': True,
            }
        )
        self.stdout.write(self.style.SUCCESS(f"Registered API Key: {api_key.key}"))

        # 3. Branding
        branding, _ = AppBranding.objects.get_or_create(
            site_name="Divine Melodies",
            defaults={
                'tagline': "Music Production, Studio & Distribution for Independent Artists",
                'site_description': "Divine Melodies Studio A, Mumbai - Devotional, Sufi and Spiritual productions mastered in Dolby Atmos.",
                'contact_email': "studio@divinemelodies.com",
                'contact_phone': "+91 22 2640 8891",
                'contact_address': "Studio A, Bandra West, Mumbai, Maharashtra 400050",
                'spotify_url': "https://spotify.com",
                'apple_music_url': "https://music.apple.com",
                'youtube_url': "https://youtube.com",
                'instagram_url': "https://instagram.com",
                'is_active': True,
            }
        )

        # 4. Roles
        roles_data = ['Singer', 'Composer', 'Producer', 'Lyricist', 'Ensemble']
        roles = {}
        for idx, role_name in enumerate(roles_data):
            role, _ = ArtistRole.objects.get_or_create(
                name=role_name,
                defaults={'order': idx}
            )
            roles[role_name] = role

        # 5. Artists
        aria_vox, _ = Artist.objects.get_or_create(
            slug='aria-vox',
            defaults={
                'name': 'Aria Vox',
                'role_display': 'Devotional Vocalist & Composer',
                'bio': 'Aria Vox is an internationally acclaimed devotional and Sufi fusion vocalist. Known for her 3.5-octave vocal range and meditative improvisations in classical raga systems.',
                'location': 'Mumbai, India',
                'followers_count': '184K',
                'is_verified': True,
                'is_featured': True,
                'spotify': 'https://open.spotify.com',
                'apple_music': 'https://music.apple.com',
                'youtube': 'https://youtube.com',
                'instagram': 'https://instagram.com',
            }
        )
        aria_vox.roles.add(roles['Singer'], roles['Composer'])

        satyam, _ = Artist.objects.get_or_create(
            slug='satyam',
            defaults={
                'name': 'Satyam',
                'role_display': 'Music Director & Multi-Instrumentalist',
                'bio': 'Pioneer of contemporary Indian classical fusion and Dolby Atmos spatial audio mixing.',
                'location': 'Pune / Mumbai',
                'followers_count': '92K',
                'is_verified': True,
                'is_featured': True,
            }
        )
        satyam.roles.add(roles['Composer'], roles['Producer'])

        priya_sharma, _ = Artist.objects.get_or_create(
            slug='priya-sharma',
            defaults={
                'name': 'Priya Sharma',
                'role_display': 'Sufi & Qawwali Vocalist',
                'bio': 'Leading Punjabi and Sufi vocalist from Amritsar, carrying forward century-old poetic ragas with rich acoustic arrangements.',
                'location': 'Amritsar / Mumbai',
                'followers_count': '115K',
                'is_verified': True,
            }
        )
        priya_sharma.roles.add(roles['Singer'])

        meera_devi, _ = Artist.objects.get_or_create(
            slug='meera-devi',
            defaults={
                'name': 'Meera Devi',
                'role_display': 'Vedic Mantra Chanter & Bansuri Artist',
                'bio': 'Specializing in early morning Raag Bhairav chants and meditative drone soundscapes.',
                'location': 'Varanasi / Mumbai',
                'followers_count': '76K',
                'is_verified': True,
            }
        )
        meera_devi.roles.add(roles['Singer'], roles['Composer'])

        # 6. Albums (Multiple songs per album, one artist can have multiple albums)
        ethereal_echoes, _ = Album.objects.get_or_create(
            slug='ethereal-echoes',
            defaults={
                'title': 'Ethereal Echoes',
                'primary_artist': aria_vox,
                'release_year': 2026,
                'genre': 'Sufi Fusion',
                'label': 'DivineMelodies',
                'description': 'Mastered in Dolby Atmos 96kHz/24-bit. Weaving analog Moog sub-harmonics with bansuri and devotional choir.',
                'is_featured': True,
                'order': 1,
            }
        )

        sufi_horizons, _ = Album.objects.get_or_create(
            slug='sufi-horizons',
            defaults={
                'title': 'Sufi Horizons',
                'primary_artist': priya_sharma,
                'release_year': 2026,
                'genre': 'Sufi',
                'label': 'Sacred Ragas',
                'description': 'Acoustic qawwali harmonium grooves paired with spacious ambient guitar swells.',
                'is_featured': True,
                'order': 2,
            }
        )

        sacred_mantras, _ = Album.objects.get_or_create(
            slug='sacred-mantras-vol-3',
            defaults={
                'title': 'Sacred Mantras Vol. 3',
                'primary_artist': meera_devi,
                'release_year': 2026,
                'genre': 'Devotional',
                'label': 'Sacred Ragas',
                'description': 'Dawn meditations and authentic Vedic chants in pristine acoustic clarity.',
                'is_featured': True,
                'order': 3,
            }
        )

        # 7. Genres & Songs (with is_trending True/False)
        genres = {}
        for idx, genre_name in enumerate(['Sufi Fusion', 'Sufi', 'Devotional', 'Ambient Raga'], start=1):
            genre_obj, _ = Genre.objects.get_or_create(
                name=genre_name,
                defaults={'order': idx, 'is_active': True}
            )
            genres[genre_name] = genre_obj

        sacred_resonance, _ = Song.objects.get_or_create(
            slug='sacred-resonance',
            defaults={
                'title': 'Sacred Resonance',
                'album': ethereal_echoes,
                'track_number': 1,
                'artist_display': 'Aria Vox · Satyam',
                'genre': genres['Sufi Fusion'],
                'language': 'Hindi',
                'duration': '05:00',
                'duration_seconds': 300,
                'audio_url': 'https://actions.google.com/sounds/v1/ambiences/humming_meditation.ogg',
                'isrc': 'ISRC-IN-D01-26-00142',
                'label': 'DivineMelodies',
                'bpm': 78,
                'base_frequency': 220.0,
                'accent_color': '#22D3EE',
                'is_trending': True,  # User requirement: trending=True
                'is_featured': True,
                'is_active': True,
                'order': 1,
                'backstory': 'Recorded live at midnight in DivineMelodies Studio A, Bandra West. Sacred Resonance weaves analog Moog sub-harmonics with classical bansuri breath and a 14-voice devotional choir mastered in Dolby Atmos.',
                'producer_credits': 'Produced & Arranged by Satyam · Mixed by Kabir Mehta · Mastered in Dolby Atmos at DivineMelodies Suite, Mumbai.',
                'lyrics': [
                    {'timeSec': 0, 'text': 'Deep within the quiet night, a single tanpura breathes'},
                    {'timeSec': 32, 'text': 'Shadows melt to amber light beneath the jasmine leaves'},
                    {'timeSec': 65, 'text': 'Saansein bani sargam, har dhadkan mein tera noor hai', 'isChorus': True},
                    {'timeSec': 98, 'text': 'Rooh ke safar mein tu hi manzil, tu hi suroor hai', 'isChorus': True},
                ]
            }
        )
        SongArtist.objects.get_or_create(song=sacred_resonance, artist=aria_vox, defaults={'role_name': 'Singer', 'is_primary': True, 'order': 1})
        SongArtist.objects.get_or_create(song=sacred_resonance, artist=satyam, defaults={'role_name': 'Composer', 'is_primary': False, 'order': 2})

        noor_e_ilahi, _ = Song.objects.get_or_create(
            slug='noor-e-ilahi',
            defaults={
                'title': 'Noor-e-Ilahi',
                'album': sufi_horizons,
                'track_number': 1,
                'artist_display': 'Priya Sharma · Kabir Ensemble',
                'genre': genres['Sufi'],
                'language': 'Punjabi',
                'duration': '04:12',
                'duration_seconds': 252,
                'audio_url': 'https://actions.google.com/sounds/v1/ambiences/tibetan_singing_bowl.ogg',
                'isrc': 'ISRC-IN-D01-26-00118',
                'label': 'Sacred Ragas',
                'bpm': 86,
                'base_frequency': 196.0,
                'accent_color': '#FBBF24',
                'is_trending': True,  # User requirement: trending=True
                'is_featured': True,
                'is_active': True,
                'order': 2,
                'backstory': 'Built around an acoustic qawwali harmonium groove paired with spacious ambient guitar swells and warm tape saturation.',
                'producer_credits': 'Composed by Kabir · Vocal Tracking via Neumann U47 Tube · Engineered at Studio B, Mumbai.',
            }
        )
        SongArtist.objects.get_or_create(song=noor_e_ilahi, artist=priya_sharma, defaults={'role_name': 'Singer', 'is_primary': True, 'order': 1})

        vedic_dawn, _ = Song.objects.get_or_create(
            slug='vedic-dawn-raaga',
            defaults={
                'title': 'Vedic Dawn (Raag Bhairav)',
                'album': sacred_mantras,
                'track_number': 1,
                'artist_display': 'Meera Devi · Satyam',
                'genre': genres['Devotional'],
                'language': 'Sanskrit',
                'duration': '04:45',
                'duration_seconds': 285,
                'audio_url': 'https://actions.google.com/sounds/v1/ambiences/rain_heavy.ogg',
                'isrc': 'ISRC-IN-D01-26-00094',
                'label': 'Sacred Ragas',
                'bpm': 72,
                'base_frequency': 432.0,
                'accent_color': '#8B5CF6',
                'is_trending': True,  # User requirement: trending=True
                'is_featured': True,
                'is_active': True,
                'order': 3,
                'backstory': 'Ancient Sanskrit verses delivered in morning Raag Bhairav over 432Hz harmonic tanpura.',
                'producer_credits': 'Mastered by Satyam at DivineMelodies Studio A.',
            }
        )
        SongArtist.objects.get_or_create(song=vedic_dawn, artist=meera_devi, defaults={'role_name': 'Singer', 'is_primary': True, 'order': 1})

        # Add a 4th song with is_trending=False to verify trending filtering works properly!
        mystic_flute, _ = Song.objects.get_or_create(
            slug='mystic-bansuri-raga',
            defaults={
                'title': 'Mystic Bansuri Meditation',
                'album': ethereal_echoes,
                'track_number': 2,
                'artist_display': 'Satyam',
                'genre': genres['Ambient Raga'],
                'language': 'Instrumental',
                'duration': '06:15',
                'duration_seconds': 375,
                'audio_url': 'https://actions.google.com/sounds/v1/ambiences/desert_wind.ogg',
                'isrc': 'ISRC-IN-D01-26-00143',
                'label': 'DivineMelodies',
                'bpm': 65,
                'base_frequency': 174.0,
                'accent_color': '#10B981',
                'is_trending': False,  # Note: is_trending=False to demonstrate filtering!
                'is_featured': False,
                'is_active': True,
                'order': 4,
                'backstory': 'Deep meditative bansuri recorded in the reverberant stone chambers of Studio A.',
                'producer_credits': 'Recorded & Mixed by Satyam.',
            }
        )
        SongArtist.objects.get_or_create(song=mystic_flute, artist=satyam, defaults={'role_name': 'Composer', 'is_primary': True, 'order': 1})

        # 8. Home Screen Top Section Config (Hero image & Featured Song on home top)
        home_config, _ = HomeScreenConfig.objects.get_or_create(
            title="Music Production, Studio & Distribution for Independent Artists",
            defaults={
                'subtitle': "Featured releases & studio spotlight recorded live in Mumbai Studio A",
                'featured_song': sacred_resonance,  # Specifically connects Sacred Resonance as top song!
                'primary_button_text': "Stream Master",
                'secondary_button_text': "View LP",
                'secondary_route': "album-detail",
                'is_active': True,
            }
        )
        self.stdout.write(self.style.SUCCESS(f"Configured Home Top Section with featured song: {sacred_resonance.title}"))

        self.stdout.write(self.style.SUCCESS("Database seeding completed successfully!"))
