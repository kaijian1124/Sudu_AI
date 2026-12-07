import unittest

from catalog import CatalogService
from services.search import HybridSearch
from state import add_shortlist_items


class SearchTests(unittest.TestCase):
    def setUp(self):
        self.search = HybridSearch(CatalogService())

    def test_ambiguous_pg16(self):
        result = self.search.find("Cable Gland PG16")
        self.assertEqual(result.status, "needs_clarification")
        self.assertEqual({hit.row["id"] for hit in result.hits[:2]}, {"P-0017", "P-0018"})

    def test_exact_and_collision(self):
        self.assertEqual(self.search.find("CBL-PVC-25").status, "selected")
        self.assertEqual(self.search.find("sw-2g-13a").status, "needs_clarification")

    def test_category_and_empty(self):
        self.assertEqual(self.search.find("cable", "Plumbing").status, "no_results")
        self.assertEqual(self.search.find("xyzzyzz").status, "no_results")

    def test_tuning_changes_exact_sku_score(self):
        self.assertNotEqual(self.search.rank("TORQMAX", sku_bonus=.15)[0].score,
                            self.search.rank("TORQMAX", sku_bonus=.25)[0].score)


class StateTests(unittest.TestCase):
    def test_merge_replace_and_no_mutation(self):
        old = {"items": [{"id": "a", "quantity": 3}]}
        result = add_shortlist_items(old, {"items": [{"id": "a", "quantity": 2}, {"id": "b", "quantity": 1}]})
        self.assertEqual([row["quantity"] for row in result["items"]], [5, 1])
        self.assertEqual(old["items"][0]["quantity"], 3)
        self.assertEqual(add_shortlist_items(result, {"replace": True, "items": []}), {"items": []})
