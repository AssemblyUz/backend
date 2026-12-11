"""Tests for catalog models, slug parity with the frontend, and the API."""

from importlib import import_module
from types import SimpleNamespace

from django.apps import apps
from django.db import connection
from django.test import TestCase
from django.urls import reverse

from core.uzlatin import to_new

from .models import Association, Partner, PartnerGroup, Project, Service, slugify_name


class SlugifyParityTests(TestCase):
    """
    These expectations come from the frontend `slugify()` in
    src/data/associations.ts. If this drifts, existing URLs 404.
    """

    def test_lowercases_and_hyphenates(self):
        self.assertEqual(slugify_name("Agribusiness Association"), "agribusiness-association")

    def test_expands_ampersand(self):
        self.assertEqual(slugify_name("Oil & Gas"), "oil-and-gas")

    def test_strips_quotes_and_parentheses(self):
        self.assertEqual(slugify_name('Chamber "Uz" (main)'), "chamber-uz-main")

    def test_trims_leading_and_trailing_hyphens(self):
        self.assertEqual(slugify_name("  Hello!  "), "hello")


class AssociationTests(TestCase):
    def test_slug_generated_from_english_name(self):
        # A name the seeded registry does not contain: slugs are unique.
        assoc = Association.objects.create(name_en="Guild of Beekeepers")
        self.assertEqual(assoc.slug, "guild-of-beekeepers")

    def test_explicit_slug_is_preserved(self):
        assoc = Association.objects.create(name_en="Whatever", slug="legacy-url")
        self.assertEqual(assoc.slug, "legacy-url")

    def test_unpublished_is_hidden_from_api(self):
        Association.objects.create(name_en="Hidden", is_published=False)
        response = self.client.get(reverse("v1:association-list"))
        # Not `== []`: the registry migration fills this table, so the list is
        # never empty. What matters is that this one row is not in it.
        self.assertNotIn("hidden", [item["slug"] for item in response.json()])

    def test_unpublished_detail_is_a_404(self):
        Association.objects.create(name_en="Hidden", is_published=False)
        url = reverse("v1:association-detail", kwargs={"slug": "hidden"})
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_detail_lookup_is_by_slug(self):
        Association.objects.create(name_en="Visible One", name_uz="Kõrinadigan")
        url = reverse("v1:association-detail", kwargs={"slug": "visible-one"})
        response = self.client.get(url, {"locale": "uz"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["name"], "Kõrinadigan")

    def test_api_does_not_publish_contact_details(self):
        Association.objects.create(
            name_en="With Contact", chairman="Someone", phone="+998 90 000 00 00"
        )
        url = reverse("v1:association-detail", kwargs={"slug": "with-contact"})
        self.assertEqual(set(self.client.get(url).json()), {"slug", "name", "activity"})

        listed = self.client.get(reverse("v1:association-list")).json()
        self.assertTrue(listed)
        for item in listed:
            self.assertEqual(set(item), {"slug", "name", "activity"})


class RegistrySeedTests(TestCase):
    """
    Migration 0003 puts the member registry in the database.

    The public page showed fifty associations while the control panel showed
    none, because nothing had ever filled this table on the server. These pin
    down that a migrated database has the registry, and that the migration never
    fights an editor over it afterwards.
    """

    REGISTRY_SIZE = 50

    @staticmethod
    def _migration():
        # The module name starts with a digit, so it cannot be a plain import.
        return import_module("catalog.migrations.0003_seed_associations")

    def _run_seed(self):
        self._migration().seed_registry(apps, SimpleNamespace(connection=connection))

    def test_migrated_database_has_the_registry(self):
        self.assertEqual(Association.objects.count(), self.REGISTRY_SIZE)
        self.assertFalse(Association.objects.filter(is_published=False).exists())

    def test_every_locale_has_a_name(self):
        for assoc in Association.objects.all():
            with self.subTest(slug=assoc.slug):
                self.assertTrue(assoc.name_uz)
                self.assertTrue(assoc.name_ru)
                self.assertTrue(assoc.name_en)

    def test_registry_order_is_preserved(self):
        orders = list(Association.objects.values_list("order", flat=True))
        self.assertEqual(orders, list(range(self.REGISTRY_SIZE)))
        self.assertEqual(Association.objects.first().slug, "agribusiness-association")

    def test_slugs_match_what_save_would_generate(self):
        # `bulk_create` bypasses `save()`, so the migration spells each slug
        # out. They must be the ones the site's URLs already use.
        for assoc in Association.objects.all():
            with self.subTest(slug=assoc.slug):
                self.assertEqual(assoc.slug, slugify_name(assoc.name_en))

    def test_uzbek_text_is_already_in_the_stored_alphabet(self):
        # ...and the `pre_save` conversion too. A row that the next save from
        # the control panel would silently rewrite was seeded wrong.
        for assoc in Association.objects.all():
            with self.subTest(slug=assoc.slug):
                self.assertEqual(assoc.name_uz, to_new(assoc.name_uz))
                self.assertEqual(assoc.activity_uz, to_new(assoc.activity_uz))

    def test_api_lists_the_registry_in_order(self):
        response = self.client.get(reverse("v1:association-list"), {"locale": "en"})
        items = response.json()
        self.assertEqual(len(items), self.REGISTRY_SIZE)
        self.assertEqual(items[0]["name"], "Agribusiness Association")
        self.assertEqual(items[0]["activity"], "Unites farmers of Uzbekistan")

    def test_seed_fills_an_empty_table(self):
        Association.objects.all().delete()
        self._run_seed()
        self.assertEqual(Association.objects.count(), self.REGISTRY_SIZE)

    def test_seed_leaves_a_managed_table_alone(self):
        # An editor has trimmed the registry down to one renamed entry. Running
        # the seed again must not bring the other forty-nine back.
        keep = Association.objects.first()
        Association.objects.exclude(pk=keep.pk).delete()
        keep.name_en = "Renamed by an editor"
        keep.save()

        self._run_seed()

        self.assertEqual(Association.objects.count(), 1)
        self.assertEqual(Association.objects.get().name_en, "Renamed by an editor")


class ProjectTests(TestCase):
    def test_blank_url_is_serialized_as_empty_string(self):
        Project.objects.create(icon="🎓", name="EDU-JOB", desc_uz="x")
        response = self.client.get(reverse("v1:project-list"), {"locale": "uz"})
        self.assertEqual(response.json()[0]["url"], "")

    def test_ordering_follows_order_field(self):
        Project.objects.create(icon="a", name="Second", order=2)
        Project.objects.create(icon="b", name="First", order=1)
        response = self.client.get(reverse("v1:project-list"))
        self.assertEqual([p["name"] for p in response.json()], ["First", "Second"])


class ServiceTests(TestCase):
    def test_unpublished_hidden(self):
        Service.objects.create(icon="⚖️", name_uz="Hidden", is_published=False)
        self.assertEqual(self.client.get(reverse("v1:service-list")).json(), [])


class PartnerGroupTests(TestCase):
    def setUp(self):
        self.group = PartnerGroup.objects.create(title_uz="Banklar", title_en="Banks")

    def test_partner_falls_back_to_untranslated_name(self):
        Partner.objects.create(group=self.group, name="EBRD")
        response = self.client.get(reverse("v1:partner-list"), {"locale": "ru"})
        self.assertEqual(response.json()[0]["items"][0]["name"], "EBRD")

    def test_partner_uses_locale_override_when_present(self):
        Partner.objects.create(
            group=self.group, name="Ministries", name_ru="Министерства"
        )
        response = self.client.get(reverse("v1:partner-list"), {"locale": "ru"})
        self.assertEqual(response.json()[0]["items"][0]["name"], "Министерства")

    def test_group_title_is_localized(self):
        response = self.client.get(reverse("v1:partner-list"), {"locale": "en"})
        self.assertEqual(response.json()[0]["title"], "Banks")

    def test_partners_are_fetched_without_n_plus_one(self):
        for i in range(5):
            Partner.objects.create(group=self.group, name=f"P{i}", order=i)
        # One query for groups, one prefetch for partners.
        with self.assertNumQueries(2):
            self.client.get(reverse("v1:partner-list"))
