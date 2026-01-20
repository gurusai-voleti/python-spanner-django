# Copyright 2024 Google LLC
#
# Use of this source code is governed by a BSD-style
# license that can be found in the LICENSE file or at
# https://developers.google.com/open-source/licenses/bsd

from django.test import TransactionTestCase
from django.db.models import F
from django.db.models.functions import Cast
from django.db.models import IntegerField
from django_spanner import USING_DJANGO_5
from tests.system.django_spanner.utils import (
    setup_instance,
    teardown_instance,
    setup_database,
    teardown_database,
)

if USING_DJANGO_5:
    from django.db.models.functions import JSONArray
    from .models import Author


class TestFuncJSONArray(TransactionTestCase):
    @classmethod
    def setUpClass(cls):
        if not USING_DJANGO_5:
            return
        setup_instance()
        setup_database()
        from django.db import connection
        with connection.schema_editor() as editor:
            editor.create_model(Author)

    @classmethod
    def tearDownClass(cls):
        if not USING_DJANGO_5:
            return
        from django.db import connection
        with connection.schema_editor() as editor:
            editor.delete_model(Author)
        teardown_database()
        teardown_instance()

    def setUp(self):
        if not USING_DJANGO_5:
            self.skipTest("Django 5.2+ required for JSONArray")

    def test_json_array_annotation(self):
        """
        Tests that JSONArray works in an annotation.
        """
        Author.objects.create(first_name="Jane", last_name="Doe", rating=5)
        
        # Annotate with a JSON array made of first_name and last_name
        # Spanner TO_JSON can take an array.
        qs = Author.objects.annotate(
            name_array=JSONArray(F("first_name"), F("last_name"))
        )
        
        # We assume the result is a JSON list (list in Python)
        # Spanner DB API handles JSON decoding if it returns JSON type.
        # However, `TO_JSON` returns JSON type.
        # Warning: Author model might not wait for stale reads if not strongly consistent?
        # TransactionTestCase usually handles this if using spanner wrapper correctly.
        
        res = qs.get(first_name="Jane")
        self.assertEqual(res.name_array, ["Jane", "Doe"])
        
        # Test with constants
        qs2 = Author.objects.annotate(
            const_array=JSONArray(1, 2, 3)
        )
        res2 = qs2.get(first_name="Jane")
        self.assertEqual(res2.const_array, [1, 2, 3])
