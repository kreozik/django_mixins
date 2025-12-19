from django.test import TestCase
from django.utils import timezone
from .models import Book, AudioBook, Movie
from .services import MediaFactory
from .mixins import DownloadableMixin


class MovieModelTest(TestCase):
    def setUp(self):
        self.movie = Movie.objects.create(
            title="Test Movie",
            creator="Test Creator",
            publication_date=timezone.now().date(),
            duration=120,
            format="HD",
            director="Test Director"
        )

    def test_movie_creation(self):
        self.assertEqual(self.movie.title, "Test Movie")
        self.assertEqual(self.movie.director, "Test Director")
        self.assertEqual(self.movie.duration, 120)
        self.assertEqual(self.movie.format, "HD")

    def test_get_description(self):
        description = self.movie.get_description()
        self.assertIn("Test Movie", description)
        self.assertIn("Test Director", description)
        self.assertIn("120 мин.", description)

    def test_play_trailer(self):
        result = self.movie.play_trailer()
        self.assertEqual(result, "Воспроизведение трейлера фильма 'Test Movie'")

    def test_get_media_type(self):
        self.assertEqual(self.movie.get_media_type(), "movie")

    def test_inheritance_from_media_item(self):
        self.assertIsInstance(self.movie, Movie)
        self.assertTrue(hasattr(self.movie, 'title'))
        self.assertTrue(hasattr(self.movie, 'creator'))

    def test_downloadable_mixin(self):
        self.assertIsInstance(self.movie, DownloadableMixin)
        self.assertTrue(hasattr(self.movie, 'download'))


class MediaFactoryTest(TestCase):
    def test_create_movie(self):
        movie_data = {
            'title': 'Factory Movie',
            'creator': 'Factory Creator',
            'publication_date': timezone.now().date(),
            'duration': 90,
            'format': '4K',
            'director': 'Factory Director'
        }
        movie = MediaFactory.create_media('movie', **movie_data)
        self.assertIsInstance(movie, Movie)
        self.assertEqual(movie.title, 'Factory Movie')
        self.assertEqual(movie.director, 'Factory Director')

    def test_get_all_media_types(self):
        types = MediaFactory.get_all_media_types()
        self.assertIn('movie', types)
        self.assertIn('book', types)
        self.assertIn('audiobook', types)

    def test_get_media_class(self):
        movie_class = MediaFactory.get_media_class('movie')
        self.assertEqual(movie_class, Movie)


class PolymorphismTest(TestCase):
    def setUp(self):
        self.book = Book.objects.create(
            title="Test Book",
            creator="Test Author",
            publication_date=timezone.now().date(),
            isbn="1234567890",
            page_count=100
        )
        self.movie = Movie.objects.create(
            title="Test Movie",
            creator="Test Creator",
            publication_date=timezone.now().date(),
            duration=120,
            format="HD",
            director="Test Director"
        )

    def test_polymorphic_behavior(self):
        media_items = [self.book, self.movie]
        descriptions = [item.get_description() for item in media_items]
        self.assertIn("Книга", descriptions[0])
        self.assertIn("Фильм", descriptions[1])
        self.assertIn("Test Director", descriptions[1])
