from django.contrib.auth.models import User
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase
from django.urls import reverse
from io import StringIO

from .models import Category, Note


class NoteCreateAndDetailTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='noteuser',
            password='TestPass123!',
        )
        self.other_user = User.objects.create_user(
            username='otheruser',
            password='TestPass123!',
        )
        self.category = Category.objects.create(
            user=self.user,
            name='Work',
        )
        self.client.login(username='noteuser', password='TestPass123!')

    def test_create_note_assigns_current_user(self):
        response = self.client.post(
            reverse('note_create'),
            {
                'title': 'My note',
                'content': 'Note content',
                'category': self.category.pk,
                'is_pinned': 'on',
            },
        )

        note = Note.objects.get(title='My note')
        self.assertEqual(note.user, self.user)
        self.assertEqual(note.category, self.category)
        self.assertTrue(note.is_pinned)
        self.assertRedirects(response, reverse('note_detail', args=[note.pk]))

    def test_create_note_rejects_blank_title(self):
        response = self.client.post(
            reverse('note_create'),
            {
                'title': '   ',
                'content': 'Note content',
                'category': '',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'A note title cannot be blank.')
        self.assertFalse(Note.objects.exists())

    def test_category_choices_only_include_current_users_categories(self):
        other_category = Category.objects.create(
            user=self.other_user,
            name='Private',
        )

        response = self.client.get(reverse('note_create'))

        self.assertContains(response, self.category.name)
        self.assertNotContains(response, other_category.name)

    def test_owner_can_view_note_detail(self):
        note = Note.objects.create(
            user=self.user,
            title='Visible',
            content='Owner content',
            category=self.category,
        )

        response = self.client.get(reverse('note_detail', args=[note.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Visible')

    def test_other_user_cannot_view_note_detail(self):
        note = Note.objects.create(
            user=self.other_user,
            title='Private',
            content='Other content',
        )

        response = self.client.get(reverse('note_detail', args=[note.pk]))

        self.assertEqual(response.status_code, 404)

    def test_owner_can_edit_note(self):
        note = Note.objects.create(
            user=self.user,
            title='Old title',
            content='Old content',
        )

        response = self.client.post(
            reverse('note_edit', args=[note.pk]),
            {
                'title': 'Updated title',
                'content': 'Updated content',
                'category': '',
            },
        )

        note.refresh_from_db()
        self.assertEqual(note.title, 'Updated title')
        self.assertEqual(note.content, 'Updated content')
        self.assertRedirects(response, reverse('note_detail', args=[note.pk]))

    def test_other_user_cannot_edit_note(self):
        note = Note.objects.create(
            user=self.other_user,
            title='Private',
            content='Other content',
        )

        response = self.client.post(
            reverse('note_edit', args=[note.pk]),
            {'title': 'Hacked', 'content': 'Hacked', 'category': ''},
        )

        self.assertEqual(response.status_code, 404)

    def test_owner_can_delete_note(self):
        note = Note.objects.create(
            user=self.user,
            title='Delete me',
            content='Delete content',
        )

        response = self.client.post(reverse('note_delete', args=[note.pk]))

        self.assertFalse(Note.objects.filter(pk=note.pk).exists())
        self.assertRedirects(response, reverse('note_list'))

    def test_other_user_cannot_delete_note(self):
        note = Note.objects.create(
            user=self.other_user,
            title='Private',
            content='Other content',
        )

        response = self.client.post(reverse('note_delete', args=[note.pk]))

        self.assertEqual(response.status_code, 404)
        self.assertTrue(Note.objects.filter(pk=note.pk).exists())

    def test_owner_can_toggle_pin(self):
        note = Note.objects.create(
            user=self.user,
            title='Pinned eventually',
            content='Content',
            is_pinned=False,
        )

        response = self.client.post(reverse('note_toggle_pin', args=[note.pk]))

        note.refresh_from_db()
        self.assertTrue(note.is_pinned)
        self.assertRedirects(response, reverse('note_detail', args=[note.pk]))


class NoteSearchAndCategoryTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='searchuser',
            password='TestPass123!',
        )
        self.other_user = User.objects.create_user(
            username='searchother',
            password='TestPass123!',
        )
        self.category = Category.objects.create(user=self.user, name='Projects')
        self.other_category = Category.objects.create(user=self.other_user, name='Private')
        self.matching_note = Note.objects.create(
            user=self.user,
            category=self.category,
            title='Django project',
            content='Build a final application',
        )
        self.other_note = Note.objects.create(
            user=self.other_user,
            title='Django secrets',
            content='Private content',
        )
        self.client.login(username='searchuser', password='TestPass123!')

    def test_search_matches_title_and_content_but_not_other_users(self):
        title_response = self.client.get(reverse('note_list'), {'q': 'Django'})
        content_response = self.client.get(reverse('note_list'), {'q': 'final application'})

        self.assertContains(title_response, 'Django project')
        self.assertNotContains(title_response, 'Django secrets')
        self.assertContains(content_response, 'Django project')

    def test_category_filter_only_returns_matching_owned_notes(self):
        Note.objects.create(
            user=self.user,
            title='Uncategorized',
            content='No category',
        )

        response = self.client.get(
            reverse('note_list'),
            {'category': self.category.pk},
        )

        self.assertContains(response, 'Django project')
        self.assertNotContains(response, 'Uncategorized')

    def test_owner_can_create_category(self):
        response = self.client.post(
            reverse('category_create'),
            {'name': 'School'},
        )

        self.assertTrue(Category.objects.filter(user=self.user, name='School').exists())
        self.assertRedirects(response, reverse('category_list'))

    def test_category_name_must_be_unique_per_user(self):
        response = self.client.post(
            reverse('category_create'),
            {'name': 'projects'},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'A category with this name already exists.')

    def test_other_user_cannot_edit_category(self):
        response = self.client.post(
            reverse('category_edit', args=[self.other_category.pk]),
            {'name': 'Changed'},
        )

        self.assertEqual(response.status_code, 404)

    def test_owner_can_delete_category_and_keep_notes(self):
        response = self.client.post(
            reverse('category_delete', args=[self.category.pk]),
        )

        self.matching_note.refresh_from_db()
        self.assertIsNone(self.matching_note.category)
        self.assertRedirects(response, reverse('category_list'))


class NotePaginationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='pageuser',
            password='TestPass123!',
        )
        self.category = Category.objects.create(
            user=self.user,
            name='Planning',
        )
        for index in range(11):
            Note.objects.create(
                user=self.user,
                category=self.category,
                title=f'Planning note {index + 1}',
                content=f'Planning content {index + 1}',
                is_pinned=index == 0,
            )
        self.client.login(username='pageuser', password='TestPass123!')

    def test_dashboard_displays_ten_notes_per_page_and_navigation(self):
        first_page = self.client.get(reverse('note_list'))
        second_page = self.client.get(reverse('note_list'), {'page': 2})

        self.assertEqual(first_page.context['paginator'].per_page, 10)
        self.assertEqual(len(first_page.context['notes']), 10)
        self.assertEqual(len(second_page.context['notes']), 1)
        self.assertContains(first_page, 'Next')
        self.assertContains(second_page, 'Previous')
        self.assertContains(first_page, 'Page 1 of 2')
        self.assertContains(second_page, 'Page 2 of 2')

    def test_pagination_preserves_search_and_category_filters(self):
        response = self.client.get(
            reverse('note_list'),
            {
                'page': 1,
                'q': 'Planning',
                'category': self.category.pk,
            },
        )

        self.assertContains(
            response,
            f'&amp;q=Planning&amp;category={self.category.pk}',
        )
        self.assertContains(response, 'Planning note 1')
        self.assertContains(response, 'Page 1 of 2')

    def test_pinned_notes_remain_first_after_pagination(self):
        response = self.client.get(reverse('note_list'))

        displayed_notes = list(response.context['notes'])
        self.assertTrue(displayed_notes[0].is_pinned)


class SeedSampleDataTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='TestPass123!',
        )
        self.regular_user = User.objects.create_user(
            username='dashboardcheck',
            password='TestPass123!',
        )
        self.existing_category = Category.objects.create(
            user=self.admin,
            name='Personal',
        )
        self.existing_note = Note.objects.create(
            user=self.admin,
            category=self.existing_category,
            title='Existing Note',
            content='This existing note must not change.',
            is_pinned=False,
        )

    def test_seed_creates_categories_and_twelve_notes_for_admin(self):
        call_command('seed_sample_data', stdout=StringIO())

        for category_name in ('Study', 'Work', 'Personal', 'Ideas', 'Reminders'):
            self.assertTrue(
                Category.objects.filter(
                    user=self.admin,
                    name=category_name,
                ).exists()
            )

        sample_notes = Note.objects.filter(
            user=self.admin,
            title__in=[
                'Final exam review plan',
                'Django project checklist',
                'Weekly meal plan',
                'Feature: note tagging',
                'Pay internet bill',
                'Database normalization exercise',
                'Team project meeting',
                'Morning routine',
                'Offline reading app idea',
                'Submit project documents',
                'Python practice problems',
                'Backup project files',
            ],
        )
        self.assertEqual(sample_notes.count(), 12)
        self.assertTrue(sample_notes.filter(is_pinned=True).count() >= 3)

    def test_seed_is_idempotent_and_preserves_existing_records(self):
        call_command('seed_sample_data', stdout=StringIO())
        call_command('seed_sample_data', stdout=StringIO())

        sample_notes = Note.objects.filter(
            user=self.admin,
        ).exclude(pk=self.existing_note.pk)
        self.assertEqual(sample_notes.count(), 12)

        self.existing_note.refresh_from_db()
        self.existing_note.category.refresh_from_db()
        self.assertEqual(self.existing_note.title, 'Existing Note')
        self.assertEqual(self.existing_note.content, 'This existing note must not change.')
        self.assertFalse(self.existing_note.is_pinned)
        self.assertEqual(self.existing_note.category.name, 'Personal')

        self.assertFalse(Note.objects.filter(user=self.regular_user).exists())
        self.assertFalse(Category.objects.filter(user=self.regular_user).exists())

    def test_missing_admin_raises_command_error(self):
        self.admin.delete()

        with self.assertRaises(CommandError):
            call_command('seed_sample_data', stdout=StringIO())
