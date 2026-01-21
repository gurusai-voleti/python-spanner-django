# Copyright 2024 Google LLC
#
# Use of this source code is governed by a BSD-style
# license that can be found in the LICENSE file or at
# https://developers.google.com/open-source/licenses/bsd

import unittest

from django.test import TransactionTestCase

from django_spanner import USING_DJANGO_5
from tests.system.django_spanner.utils import (
    setup_database,
    setup_instance,
    teardown_database,
    teardown_instance,
)

if USING_DJANGO_5:
    from .models import CompositeModel


@unittest.skipIf(
    not USING_DJANGO_5, "Django 5.2+ required for CompositePrimaryKey"
)
class TestCompositePK(TransactionTestCase):
    @classmethod
    def setUpClass(cls):
        setup_instance()
        setup_database()
        from django.db import connection

        with connection.schema_editor() as editor:
            editor.create_model(CompositeModel)

    @classmethod
    def tearDownClass(cls):
        from django.db import connection

        with connection.schema_editor() as editor:
            editor.delete_model(CompositeModel)
        teardown_database()
        teardown_instance()

    def setUp(self):
        pass

    def test_composite_pk_create_and_retrieve(self):
        """
        Tests creation and retrieval of a model with CompositePrimaryKey.
        """
        # Create instance
        CompositeModel.objects.create(
            first_name="John", last_name="Doe", email="john.doe@example.com"
        )

        # Retrieve using composite tuple (first_name, last_name)
        # Django 5.2 should support .get(pk=('John', 'Doe')) or similar if supported
        # Or standard .get(first_name='John', last_name='Doe')

        # Retrieve by PK explicitly
        # In Django Composite PK proposal, pk might be a tuple.
        fetched = CompositeModel.objects.get(pk=("John", "Doe"))
        self.assertEqual(fetched.email, "john.doe@example.com")

        # Verify pk attribute
        self.assertEqual(fetched.pk, ("John", "Doe"))

        # Update
        fetched.email = "johndoe@google.com"
        fetched.save()

        fetched_again = CompositeModel.objects.get(pk=("John", "Doe"))
        self.assertEqual(fetched_again.email, "johndoe@google.com")
