from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from notes.models import Category, Note


class Command(BaseCommand):
    help = "Add 12 realistic sample notes for admin. Usage: python manage.py seed_sample_data"

    CATEGORY_NAMES = ('Study', 'Work', 'Personal', 'Ideas', 'Reminders')

    SAMPLE_NOTES = (
        (
            'Final exam review plan',
            'Study',
            'Review databases, ERD design, SQL joins, Django models, and authentication before the final exam. '
            'Complete two practice exercises each evening and summarize difficult topics.',
            True,
        ),
        (
            'Django project checklist',
            'Work',
            'Confirm migrations, run the full test suite, verify login and registration, check ownership rules, '
            'and prepare screenshots for the IT373 project submission.',
            True,
        ),
        (
            'Weekly meal plan',
            'Personal',
            'Plan breakfasts, packed lunches, and dinners for the week. Check the pantry before shopping '
            'and prioritize vegetables, fruit, rice, and protein.',
            False,
        ),
        (
            'Feature: note tagging',
            'Ideas',
            'Explore a tag system that allows users to assign multiple labels to a note. Consider tag autocomplete, '
            'tag filtering, and removing unused tags automatically.',
            False,
        ),
        (
            'Pay internet bill',
            'Reminders',
            'Pay the monthly internet bill before the due date. Save the receipt and update the household expense log.',
            True,
        ),
        (
            'Database normalization exercise',
            'Study',
            'Practice converting a small inventory system from 1NF to 3NF. Identify repeating groups, partial '
            'dependencies, and transitive dependencies.',
            False,
        ),
        (
            'Team project meeting',
            'Work',
            'Prepare an agenda for the project meeting: progress updates, blockers, testing status, UI improvements, '
            'and responsibilities for the next session.',
            False,
        ),
        (
            'Morning routine',
            'Personal',
            'Start the day with ten minutes of planning, a short walk, breakfast, and a review of the most important '
            'task before opening social media.',
            False,
        ),
        (
            'Offline reading app idea',
            'Ideas',
            'Build a simple offline reading organizer that stores articles, highlights, and annotations on the device '
            'so they remain accessible without an internet connection.',
            False,
        ),
        (
            'Submit project documents',
            'Reminders',
            'Submit the final report, source code folder, database backup, and presentation slides before the deadline.',
            False,
        ),
        (
            'Python practice problems',
            'Study',
            'Complete practice problems covering list comprehensions, dictionaries, exception handling, file input/output, '
            'and basic object-oriented programming.',
            False,
        ),
        (
            'Backup project files',
            'Work',
            'Create a clean backup of the Django project, export the SQLite database, and confirm the README and '
            'requirements file are included in the submission folder.',
            False,
        ),
    )

    def handle(self, *args, **options):
        try:
            admin = User.objects.get(username='admin', is_superuser=True)
        except User.DoesNotExist:
            raise CommandError("A superuser account named 'admin' does not exist.")

        created_categories = 0
        created_notes = 0

        with transaction.atomic():
            categories = {}
            for name in self.CATEGORY_NAMES:
                category, created = Category.objects.get_or_create(
                    user=admin,
                    name=name,
                )
                categories[name] = category
                if created:
                    created_categories += 1

            for title, category_name, content, is_pinned in self.SAMPLE_NOTES:
                note, created = Note.objects.get_or_create(
                    user=admin,
                    title=title,
                    defaults={
                        'category': categories[category_name],
                        'content': content,
                        'is_pinned': is_pinned,
                    },
                )
                if created:
                    created_notes += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Seed complete: created {created_notes} notes and '
                f'{created_categories} categories for admin.'
            )
        )
