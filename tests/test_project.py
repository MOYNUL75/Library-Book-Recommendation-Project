import tempfile
import unittest
from pathlib import Path
import pandas as pd

from main import BookCatalog, BookRecommender, DATA_FILE


class TestLibraryRecommender(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = BookCatalog(DATA_FILE)
        cls.catalog.load_data()
        cls.catalog.validate_and_clean()
        cls.recommender = BookRecommender(cls.catalog)

    def test_unknown_book_id(self):
        with self.assertRaises(KeyError):
            self.recommender.recommend_for_book("UNKNOWN", k=3)

    def test_empty_keyword_query(self):
        with self.assertRaises(ValueError):
            self.recommender.recommend_for_keywords("   ", k=3)

    def test_duplicate_ids_and_titles_removed(self):
        ids_unique = self.catalog.books["book_id"].is_unique
        titles_unique = self.catalog.books["title_key"].is_unique
        self.assertTrue(ids_unique)
        self.assertTrue(titles_unique)
        self.assertLess(len(self.catalog.books), len(self.catalog.raw_data))

    def test_missing_keywords_handled(self):
        self.assertTrue(self.catalog.books["keywords"].notna().all())
        self.assertGreaterEqual(int(self.catalog.books["keywords"].eq("").sum()), 1)

    def test_k_larger_than_catalog(self):
        result = self.recommender.recommend_for_keywords("python", k=500)
        self.assertLessEqual(len(result), len(self.catalog.books))
        self.assertIn("similarity_score", result.columns)
        self.assertIn("justification", result.columns)

    def test_query_book_excluded(self):
        result = self.recommender.recommend_for_book("B002", k=10)
        self.assertNotIn("B002", result["book_id"].tolist())


if __name__ == "__main__":
    unittest.main()
