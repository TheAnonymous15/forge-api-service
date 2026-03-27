# -*- coding: utf-8 -*-
"""
Test Database Middleware
========================
Routes API requests from the documentation test area to the test database.
This ensures that test data doesn't pollute the production database.
"""
import threading
from django.conf import settings


# Thread-local storage for database routing
_thread_locals = threading.local()


def get_current_db():
    """Get the current database alias for this thread."""
    return getattr(_thread_locals, 'db_alias', 'default')


def set_current_db(db_alias):
    """Set the current database alias for this thread."""
    _thread_locals.db_alias = db_alias


def clear_current_db():
    """Clear the current database alias for this thread."""
    if hasattr(_thread_locals, 'db_alias'):
        del _thread_locals.db_alias


class TestDatabaseRouter:
    """
    Database router that directs queries to the test database
    when the request comes from the API docs test area.
    """

    def db_for_read(self, model, **hints):
        """Return the database to use for read operations."""
        return get_current_db()

    def db_for_write(self, model, **hints):
        """Return the database to use for write operations."""
        return get_current_db()

    def allow_relation(self, obj1, obj2, **hints):
        """Allow relations between objects in the same database."""
        return True

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        """Allow migrations on all databases."""
        return True


class TestDatabaseMiddleware:
    """
    Middleware that switches to the test database for requests
    from the API documentation test area.

    Requests with the header X-Test-Mode: true will use the test database.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Check if this is a test request from the docs
        is_test_mode = request.headers.get('X-Test-Mode', '').lower() == 'true'

        # Also check for a query parameter (for browser-based testing)
        if not is_test_mode:
            is_test_mode = request.GET.get('_test_mode', '').lower() == 'true'

        if is_test_mode:
            # Switch to test database
            set_current_db('test_api')
            # Add header to response to confirm test mode
            response = self.get_response(request)
            response['X-Test-Mode'] = 'true'
            response['X-Database'] = 'test_api'
            # Clear the thread-local after request
            clear_current_db()
            return response

        # Normal request - use default database
        clear_current_db()
        return self.get_response(request)

