# -*- coding: utf-8 -*-
"""
Setup Test Database
===================
Management command to initialize and migrate the test database.
"""
from django.core.management.base import BaseCommand
from django.core.management import call_command
from django.conf import settings


class Command(BaseCommand):
    help = 'Initialize and migrate the test database for API documentation testing'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Reset (delete and recreate) the test database',
        )
        parser.add_argument(
            '--flush',
            action='store_true',
            help='Flush all data from the test database',
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE('Setting up test database...'))

        # Check if test_api database is configured
        if 'test_api' not in settings.DATABASES:
            self.stdout.write(self.style.ERROR(
                'Test database "test_api" is not configured in settings.DATABASES'
            ))
            return

        # Reset if requested
        if options['reset']:
            self.stdout.write(self.style.WARNING('Resetting test database...'))
            # For SQLite, we can just delete the file
            db_config = settings.DATABASES['test_api']
            if 'sqlite' in db_config.get('ENGINE', ''):
                import os
                db_path = db_config.get('NAME', '')
                if db_path and os.path.exists(db_path):
                    os.remove(db_path)
                    self.stdout.write(self.style.SUCCESS(f'Deleted {db_path}'))

        # Flush if requested
        if options['flush']:
            self.stdout.write(self.style.WARNING('Flushing test database...'))
            call_command('flush', '--database=test_api', '--no-input')
            self.stdout.write(self.style.SUCCESS('Test database flushed'))

        # Run migrations on test database
        self.stdout.write(self.style.NOTICE('Running migrations on test database...'))
        call_command('migrate', '--database=test_api', verbosity=1)

        self.stdout.write(self.style.SUCCESS(
            '\n✅ Test database setup complete!\n'
            '   All API requests from the documentation page will use this database.\n'
            '   Test data is completely isolated from production.\n'
        ))

