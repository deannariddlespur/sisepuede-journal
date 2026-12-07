from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import JournalEntry


class EntriesListTests(TestCase):
    def setUp(self):
        self.author = User.objects.create_user('author', password='pw')
        self.published = JournalEntry.objects.create(
            title='Published entry', content='Hello', author=self.author, is_published=True,
        )
        self.draft = JournalEntry.objects.create(
            title='Draft entry', content='Secret', author=self.author, is_published=False,
        )

    def test_guest_sees_published_entries_only(self):
        response = self.client.get(reverse('entries_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Published entry')
        self.assertNotContains(response, 'Draft entry')

    def test_author_sees_own_drafts(self):
        self.client.login(username='author', password='pw')
        response = self.client.get(reverse('entries_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Published entry')
        self.assertContains(response, 'Draft entry')


class PathEventsCalendarTests(TestCase):
    def test_valid_month(self):
        response = self.client.get(reverse('path_events_calendar'), {'year': 2026, 'month': 3})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['year'], 2026)
        self.assertEqual(response.context['month'], 3)

    def test_out_of_range_month_or_year_falls_back_to_current_month(self):
        for params in (
            {'year': 2026, 'month': 13},
            {'year': 2026, 'month': 0},
            {'year': 2026, 'month': -1},
            {'year': 0, 'month': 5},
            {'year': 9999, 'month': 12},
            {'year': 10000, 'month': 1},
            {'year': 'abc', 'month': 5},
        ):
            with self.subTest(params=params):
                response = self.client.get(reverse('path_events_calendar'), params)
                self.assertEqual(response.status_code, 200)
                now = response.context['now']
                self.assertEqual(response.context['year'], now.year)
                self.assertEqual(response.context['month'], now.month)
