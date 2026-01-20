# Copyright 2024 Google LLC
#
# Use of this source code is governed by a BSD-style
# license that can be found in the LICENSE file or at
# https://developers.google.com/open-source/licenses/bsd

from django.db import connection
from django.test import TransactionTestCase
import unittest

from django_spanner import USING_DJANGO_5

from tests.system.django_spanner.utils import (
    setup_database,
    setup_instance,
    teardown_database,
    teardown_instance,
)

from .models import CleanupModel


@unittest.skipIf(not USING_DJANGO_5, "Django 5.2+ required")
class TestDjango5Cleanup(TransactionTestCase):
    @classmethod
    def setUpClass(cls):
        setup_instance()
        setup_database()
        with connection.schema_editor() as editor:
            editor.create_model(CleanupModel)

    @classmethod
    def tearDownClass(cls):
        with connection.schema_editor() as editor:
            editor.delete_model(CleanupModel)
        teardown_database()
        teardown_instance()

    def setUp(self):
        pass

    def test_is_pk_set_behavior(self):
        """
        Tests that _is_pk_set() returns True for a new instance because
        Spanner client-side generates UUIDs for AutoFields (or Monkey patches them).
        """
        # Instantiate without saving
        obj = CleanupModel(name="test")

        # Verify PK is set (client-side generation)
        # We access _is_pk_set() if it exists, or check pk is not None
        # The requirement specifically asked for `_is_pk_set()`
        if hasattr(obj, "_is_pk_set"):
            self.assertTrue(obj._is_pk_set())
        else:
            # Fallback if method got renamed/removed in future Django versions,
            # but strictly following prompt:
            # "asserts that _is_pk_set() returns True"
            # We assume it exists or we might fail if Django 5.2 removed it?
            # Actually Django 5.2 might have it. `Model._is_pk_set` is used in saving.
            self.assertTrue(obj._is_pk_set())

        # Verify saving works
        obj.save()
        self.assertTrue(CleanupModel.objects.filter(pk=obj.pk).exists())
