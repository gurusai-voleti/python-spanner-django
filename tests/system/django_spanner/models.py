# Copyright 2021 Google LLC
#
# Use of this source code is governed by a BSD-style
# license that can be found in the LICENSE file or at
# https://developers.google.com/open-source/licenses/bsd

"""
Different models used by system tests in django-spanner code.
"""
from django.db import models
from django_spanner import USING_DJANGO_3


class Author(models.Model):
    first_name = models.CharField(max_length=20)
    last_name = models.CharField(max_length=20)
    rating = models.DecimalField()


class Number(models.Model):
    num = models.DecimalField()

    def __str__(self):
        return str(self.num)


class Event(models.Model):
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()

    class Meta:
        constraints = [
            models.CheckConstraint(
                check=models.Q(end_date__gt=models.F("start_date")),
                name="check_start_date",
            ),
        ]


if USING_DJANGO_3:

    class Detail(models.Model):
        value = models.JSONField()


class CleanupModel(models.Model):
    name = models.CharField(max_length=10)


from django_spanner import USING_DJANGO_5

if USING_DJANGO_5:
    class Inventory(models.Model):
        price = models.IntegerField()
        quantity = models.IntegerField()
        total_value = models.GeneratedField(
            expression=models.F("price") * models.F("quantity"),
            output_field=models.IntegerField(),
            db_persist=True,
        )
        status = models.CharField(max_length=10, db_default="active")

    class CompositeModel(models.Model):
        first_name = models.CharField(max_length=50)
        last_name = models.CharField(max_length=50)
        email = models.CharField(max_length=100)
        
        class Meta:
            constraints = [
                models.UniqueConstraint(
                     fields=["first_name", "last_name"], name="unique_name"
                ),
            ]
            # Django 5.2 CompositePrimaryKey syntax
            # It replaces 'primary_key=True' on fields?
            # Or is it a field type?
            # Instruction says: pk = models.CompositePrimaryKey('col1', 'col2')
            # But wait, usually it is defined in Meta or as a field assignment to 'id' or 'pk'?
            # Actually standard Django 5.2 proposal for Composite PK might be:
            # pk = models.CompositePrimaryKey('first_name', 'last_name')
            # I will use that.
        pk = models.CompositePrimaryKey("first_name", "last_name")



