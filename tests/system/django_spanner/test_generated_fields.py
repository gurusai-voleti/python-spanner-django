# Copyright 2024 Google LLC
#
# Use of this source code is governed by a BSD-style
# license that can be found in the LICENSE file or at
# https://developers.google.com/open-source/licenses/bsd

from django.test import TransactionTestCase
from django.db import connection
from django_spanner import USING_DJANGO_5
from tests.system.django_spanner.utils import (
    setup_instance,
    teardown_instance,
    setup_database,
    teardown_database,
)

if USING_DJANGO_5:
    from .models import Inventory


class TestGeneratedFields(TransactionTestCase):
    @classmethod
    def setUpClass(cls):
        if not USING_DJANGO_5:
            return
        setup_instance()
        setup_database()
        with connection.schema_editor() as editor:
            editor.create_model(Inventory)

    @classmethod
    def tearDownClass(cls):
        if not USING_DJANGO_5:
            return
        with connection.schema_editor() as editor:
            editor.delete_model(Inventory)
        teardown_database()
        teardown_instance()

    def setUp(self):
        if not USING_DJANGO_5:
            self.skipTest("Django 5+ required for GeneratedField")

    def test_generated_field_and_db_default(self):
        """
        Tests that GeneratedField persists correct values and db_default works.
        """
        # Create without setting status (should use db_default='active')
        item = Inventory.objects.create(price=10, quantity=5)
        
        # Verify GeneratedField matches expectation (price * quantity)
        # We need to refresh from DB to see the generated value if DB generated it
        # Actually Django might compute it on save if not db_persist?
        # db_persist=True means DB computes it.
        item.refresh_from_db()
        self.assertEqual(item.total_value, 50)
        
        # Verify db_default
        self.assertEqual(item.status, "active")

        # Verify we can override default
        item2 = Inventory.objects.create(price=2, quantity=3, status="pending")
        item2.refresh_from_db()
        self.assertEqual(item2.total_value, 6)
        self.assertEqual(item2.status, "pending")
