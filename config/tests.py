from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from branding.models import AppBranding
from artists.models import Artist
from albums.models import Album
from songs.models import Genre, Song
from home.models import HomeScreenConfig
from api_management.models import APIKey

class DivineMelodiesAPITestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

        # Create API key
        self.api_key = APIKey.objects.create(
            name="Test Client",
            key="test-secret-key-12345",
            is_active=True
        )

        # Get or create Genre (already created by migration 0003)
        self.genre = Genre.objects.filter(slug="sufi-fusion").first()
        if not self.genre:
            self.genre = Genre.objects.create(name="Sufi Fusion", slug="sufi-fusion")

        self.genre_ambient = Genre.objects.filter(slug="ambient-raga").first()
        if not self.genre_ambient:
            self.genre_ambient = Genre.objects.create(name="Ambient Raga", slug="ambient-raga")

        # Create Branding
        self.branding = AppBranding.objects.create(
            site_name="Divine Melodies",
            tagline="Music Production, Studio & Distribution",
            is_active=True
        )

        # Create Artist
        self.artist = Artist.objects.create(
            name="Aria Vox",
            slug="aria-vox",
            role_display="Devotional Vocalist",
            location="Mumbai, India",
            is_verified=True,
            is_active=True
        )

        # Create Album (Demonstrates multiple songs in one album)
        self.album = Album.objects.create(
            title="Ethereal Echoes",
            slug="ethereal-echoes",
            primary_artist=self.artist,
            release_year=2026,
            genre="Sufi Fusion",
            is_active=True
        )

        # Create Songs (One trending=True, One trending=False)
        self.song_trending = Song.objects.create(
            title="Sacred Resonance",
            slug="sacred-resonance",
            album=self.album,
            track_number=1,
            artist_display="Aria Vox · Satyam",
            genre=self.genre,
            duration="05:00",
            duration_seconds=300,
            is_trending=True,
            is_active=True
        )

        self.song_non_trending = Song.objects.create(
            title="Mystic Flute",
            slug="mystic-flute",
            album=self.album,
            track_number=2,
            artist_display="Satyam",
            genre=self.genre_ambient,
            duration="04:00",
            duration_seconds=240,
            is_trending=False,
            is_active=True
        )

        # Home Config (Featured song on home top)
        self.home_config = HomeScreenConfig.objects.create(
            title="Welcome to Divine Melodies",
            subtitle="Studio Spotlight",
            featured_song=self.song_trending,
            is_active=True
        )

    def test_branding_api(self):
        response = self.client.get('/api/branding/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['site_name'], "Divine Melodies")
        self.assertEqual(response.data['tagline'], "Music Production, Studio & Distribution")

    def test_home_config_api(self):
        response = self.client.get('/api/home/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['title'], "Welcome to Divine Melodies")
        self.assertIsNotNone(response.data['featured_song_detail'])
        self.assertEqual(response.data['featured_song_detail']['title'], "Sacred Resonance")
        self.assertEqual(response.data['featured_song_detail']['slug'], "sacred-resonance")

    def test_songs_pagination(self):
        response = self.client.get('/api/songs/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('count', response.data)
        self.assertIn('total_pages', response.data)
        self.assertIn('results', response.data)
        self.assertEqual(response.data['count'], 2)

    def test_languages_api(self):
        response = self.client.get('/api/languages/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results'][0]['name'], 'Hindi')
        self.assertEqual(response.data['results'][0]['song_count'], 2)

    def test_trending_filter_true(self):
        """User requirement: Trending section should only return songs with is_trending=True"""
        response = self.client.get('/api/songs/?trending=true')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results'][0]['title'], "Sacred Resonance")
        self.assertTrue(response.data['results'][0]['is_trending'])

    def test_trending_filter_false(self):
        response = self.client.get('/api/songs/?trending=false')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results'][0]['title'], "Mystic Flute")
        self.assertFalse(response.data['results'][0]['is_trending'])

    def test_album_with_multiple_songs(self):
        """User requirement: For albums multiple songs can be in the one album"""
        response = self.client.get('/api/albums/ethereal-echoes/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['title'], "Ethereal Echoes")
        self.assertEqual(response.data['song_count'], 2)
        self.assertEqual(len(response.data['songs']), 2)
        self.assertEqual(response.data['songs'][0]['title'], "Sacred Resonance")
        self.assertEqual(response.data['songs'][1]['title'], "Mystic Flute")

    def test_artist_api(self):
        response = self.client.get('/api/artists/aria-vox/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['name'], "Aria Vox")

    def test_api_key_authentication(self):
        """Testing API Key access via X-API-Key header"""
        client = APIClient()
        client.credentials(HTTP_X_API_KEY='test-secret-key-12345')
        response = client.get('/api/songs/')
        self.assertEqual(response.status_code, 200)

    def test_security_headers(self):
        """Verify security headers are applied to responses"""
        response = self.client.get('/api/branding/')
        self.assertEqual(response.headers.get('X-Content-Type-Options'), 'nosniff')
        self.assertEqual(response.headers.get('X-Frame-Options'), 'SAMEORIGIN')

    def test_api_key_query_param_is_ignored(self):
        """Keys in the URL leak into logs, so only the header is honoured."""
        response = APIClient().get('/api/songs/?api_key=definitely-invalid')
        self.assertEqual(response.status_code, 200)  # treated as anonymous, not as a bad key

    def test_invalid_api_key_rejected(self):
        client = APIClient()
        client.credentials(HTTP_X_API_KEY='wrong-key')
        self.assertIn(client.get('/api/songs/').status_code, (401, 403))

    def test_master_key_user_is_not_staff(self):
        from django.contrib.auth.models import User
        from django.test import override_settings
        with override_settings(API_SECRET_KEY='master-test-key'):
            client = APIClient()
            client.credentials(HTTP_X_API_KEY='master-test-key')
            self.assertEqual(client.get('/api/songs/').status_code, 200)
        user = User.objects.get(username='system_api')
        self.assertFalse(user.is_staff)
        self.assertFalse(user.has_usable_password())
