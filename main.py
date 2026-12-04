"""
Project D: Library Book Recommendation Prototype
A beginner-friendly, content-based recommender using transparent keyword overlap.
Run: python main.py
"""
from pathlib import Path
import re
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "data" / "books.csv"
OUTPUT_DIR = ROOT / "outputs"
CHART_DIR = OUTPUT_DIR / "charts"

REQUIRED_COLUMNS = ["book_id", "title", "author", "category", "keywords", "year", "rating"]


def normalize_text(value):
    """Lowercase text and keep only letters/numbers separated by spaces."""
    if pd.isna(value):
        return ""
    value = str(value).lower().strip()
    return re.sub(r"[^a-z0-9]+", " ", value).strip()


def tokenize(text):
    """Convert text into a set of unique words."""
    return set(normalize_text(text).split())


class BookCatalog:
    """Loads, cleans, searches, filters and analyzes a book catalog."""

    def __init__(self, file_path):
        self.file_path = Path(file_path)
        self.raw_data = pd.DataFrame()
        self.books = pd.DataFrame()
        self.validation_issues = []

    def load_data(self):
        """Read the CSV file and check its structure."""
        if not self.file_path.exists():
            raise FileNotFoundError(f"Catalog file not found: {self.file_path}")
        try:
            self.raw_data = pd.read_csv(self.file_path)
        except pd.errors.EmptyDataError as exc:
            raise ValueError("The CSV file is empty.") from exc
        except pd.errors.ParserError as exc:
            raise ValueError("The CSV file format is invalid.") from exc

        missing_columns = [c for c in REQUIRED_COLUMNS if c not in self.raw_data.columns]
        if missing_columns:
            raise ValueError("Missing required columns: " + ", ".join(missing_columns))
        return self.raw_data

    def validate_and_clean(self):
        """Normalize fields, handle missing values and remove duplicate IDs/titles."""
        if self.raw_data.empty:
            raise ValueError("Load the catalog before cleaning it.")

        data = self.raw_data.copy()
        for col in ["book_id", "title", "author", "category", "keywords"]:
            data[col] = data[col].fillna("").astype(str).str.strip()

        # Keep only records with essential identity fields.
        before = len(data)
        data = data[(data["book_id"] != "") & (data["title"] != "")]
        removed_empty_identity = before - len(data)

        # Normalize title for consistent duplicate detection.
        data["title_key"] = data["title"].map(normalize_text)
        duplicate_id_count = int(data["book_id"].duplicated(keep="first").sum())
        data = data.drop_duplicates(subset=["book_id"], keep="first")
        duplicate_title_count = int(data["title_key"].duplicated(keep="first").sum())
        data = data.drop_duplicates(subset=["title_key"], keep="first")

        # Missing keywords become empty text; missing ratings remain missing and are
        # excluded from rating averages rather than inventing a rating.
        data["keywords"] = data["keywords"].fillna("")
        data["year"] = pd.to_numeric(data["year"], errors="coerce")
        data["rating"] = pd.to_numeric(data["rating"], errors="coerce")
        invalid_year = data["year"].notna() & ~data["year"].between(1000, 2100)
        invalid_rating = data["rating"].notna() & ~data["rating"].between(0, 5)
        self.validation_issues = [
            f"Removed {removed_empty_identity} row(s) with missing book ID/title.",
            f"Removed {duplicate_id_count} duplicate book ID row(s), keeping first occurrence.",
            f"Removed {duplicate_title_count} duplicate normalized title row(s), keeping first occurrence.",
            f"Found {int(data['keywords'].eq('').sum())} record(s) with missing/empty keywords; treated as no keywords.",
            f"Found {int(data['rating'].isna().sum())} missing/non-numeric rating(s); retained as NA.",
            f"Found {int(invalid_year.sum())} invalid year(s) and {int(invalid_rating.sum())} invalid rating(s).",
        ]
        data.loc[invalid_year, "year"] = np.nan
        data.loc[invalid_rating, "rating"] = np.nan
        data["title_key"] = data["title"].map(normalize_text)
        data["search_text"] = (
            data["title"].fillna("") + " " +
            data["author"].fillna("") + " " +
            data["category"].fillna("") + " " +
            data["keywords"].fillna("")
        ).map(normalize_text)
        data = data.reset_index(drop=True)
        self.books = data
        return self.books

    def search(self, query):
        """Search title, author, category and keywords."""
        query_words = tokenize(query)
        if not query_words:
            return self.books.iloc[0:0].copy()
        mask = self.books["search_text"].apply(
            lambda text: bool(query_words.intersection(tokenize(text)))
        )
        return self.books.loc[mask].copy()

    def filter_books(self, category=None, min_year=None, max_year=None, min_rating=None):
        """Apply optional category, year and rating filters."""
        result = self.books.copy()
        if category:
            result = result[result["category"].str.casefold() == category.casefold()]
        if min_year is not None:
            result = result[result["year"] >= min_year]
        if max_year is not None:
            result = result[result["year"] <= max_year]
        if min_rating is not None:
            result = result[result["rating"] >= min_rating]
        return result

    def statistics(self):
        """Return grouped summaries using Pandas and NumPy."""
        category_summary = self.books.groupby("category", dropna=False).agg(
            book_count=("book_id", "count"),
            mean_rating=("rating", "mean")
        ).reset_index()
        valid_ratings = self.books["rating"].dropna().to_numpy(dtype=float)
        rating_stats = {
            "mean": float(np.mean(valid_ratings)) if len(valid_ratings) else float("nan"),
            "median": float(np.median(valid_ratings)) if len(valid_ratings) else float("nan"),
            "std": float(np.std(valid_ratings)) if len(valid_ratings) else float("nan"),
        }
        year_summary = self.books.groupby("year", dropna=True).size().reset_index(name="book_count")
        return category_summary, rating_stats, year_summary

    def create_charts(self):
        """Save the two required charts."""
        CHART_DIR.mkdir(parents=True, exist_ok=True)
        category_summary, _, _ = self.statistics()

        plt.figure(figsize=(9, 5))
        plt.bar(category_summary["category"], category_summary["book_count"])
        plt.title("Number of Books by Category")
        plt.xlabel("Book Category")
        plt.ylabel("Number of Books")
        plt.xticks(rotation=25, ha="right")
        plt.tight_layout()
        plt.savefig(CHART_DIR / "books_by_category.png", dpi=160)
        plt.close()

        rated = self.books.dropna(subset=["rating", "year"]).copy()
        plt.figure(figsize=(9, 5))
        plt.scatter(rated["year"], rated["rating"], alpha=0.75, label="Book rating")
        if len(rated) >= 2:
            yearly = rated.groupby("year")["rating"].mean()
            plt.plot(yearly.index, yearly.values, marker="o", label="Average rating by year")
        plt.title("Book Ratings by Publication Year")
        plt.xlabel("Publication Year")
        plt.ylabel("Rating (out of 5)")
        plt.ylim(0, 5.2)
        plt.legend()
        plt.tight_layout()
        plt.savefig(CHART_DIR / "ratings_by_year.png", dpi=160)
        plt.close()


class BookRecommender:
    """Ranks books using Jaccard keyword similarity with optional filters."""

    def __init__(self, catalog):
        self.catalog = catalog

    def _book_terms(self, row):
        # Title, category and keywords make the recommendation interpretable.
        return tokenize(f"{row['title']} {row['category']} {row['keywords']}")

    def recommend_for_book(self, book_id, k=5, category=None, min_year=None, max_year=None, min_rating=None):
        matches = self.catalog.books[self.catalog.books["book_id"] == str(book_id)]
        if matches.empty:
            raise KeyError(f"Unknown book ID: {book_id}")
        query_book = matches.iloc[0]
        query_terms = self._book_terms(query_book)
        if not query_terms:
            raise ValueError("The selected book has no usable title/category/keyword terms.")
        candidates = self.catalog.filter_books(category, min_year, max_year, min_rating)
        candidates = candidates[candidates["book_id"] != str(book_id)].copy()
        return self._rank(query_terms, candidates, k, query_label=query_book["title"])

    def recommend_for_keywords(self, keywords, k=5, category=None, min_year=None, max_year=None, min_rating=None):
        query_terms = tokenize(keywords)
        if not query_terms:
            raise ValueError("Keyword query cannot be empty. Enter one or more words.")
        candidates = self.catalog.filter_books(category, min_year, max_year, min_rating)
        return self._rank(query_terms, candidates, k, query_label=keywords)

    def _rank(self, query_terms, candidates, k, query_label):
        if not isinstance(k, int) or k < 1:
            raise ValueError("k must be a positive integer.")
        if candidates.empty:
            return pd.DataFrame(columns=["book_id", "title", "author", "category", "similarity_score", "matched_terms", "justification"])
        scores = []
        for _, row in candidates.iterrows():
            book_terms = self._book_terms(row)
            common = query_terms.intersection(book_terms)
            union = query_terms.union(book_terms)
            score = len(common) / len(union) if union else 0.0
            scores.append((score, ", ".join(sorted(common))))
        candidates["similarity_score"] = [item[0] for item in scores]
        candidates["matched_terms"] = [item[1] for item in scores]
        candidates = candidates[candidates["similarity_score"] > 0].copy()
        if candidates.empty:
            # Sensible fallback: return best-rated books from the filtered catalog,
            # clearly mark that no keyword overlap was found.
            # Use the already-filtered candidate set so the query book remains excluded.
            fallback = candidates.copy()
            fallback = fallback.sort_values(["rating", "title"], ascending=[False, True], na_position="last")
            fallback = fallback.head(k)
            fallback["similarity_score"] = 0.0
            fallback["matched_terms"] = ""
            fallback["justification"] = "Fallback: no keyword overlap; selected by available rating/title order."
            return fallback[["book_id", "title", "author", "category", "similarity_score", "matched_terms", "justification"]]
        candidates["justification"] = candidates.apply(
            lambda r: f"Shares {r['matched_terms']} with query; Jaccard score = {r['similarity_score']:.3f}."
            if r["matched_terms"] else "No exact shared terms.",
            axis=1
        )
        candidates = candidates.sort_values(
            ["similarity_score", "rating", "title"],
            ascending=[False, False, True],
            na_position="last"
        )
        return candidates[["book_id", "title", "author", "category", "similarity_score", "matched_terms", "justification"]].head(k).reset_index(drop=True)


def save_sample_recommendations(recommender):
    """Run three documented example queries and save their combined results."""
    examples = [
        ("Book ID B002", "book", "B002"),
        ("Book ID B014", "book", "B014"),
        ("Keywords: climate environment", "keywords", "climate environment"),
    ]
    frames = []
    for label, query_type, value in examples:
        if query_type == "book":
            result = recommender.recommend_for_book(value, k=5)
        else:
            result = recommender.recommend_for_keywords(value, k=5)
        result.insert(0, "query", label)
        frames.append(result)
    combined = pd.concat(frames, ignore_index=True)
    OUTPUT_DIR.mkdir(exist_ok=True)
    combined.to_csv(OUTPUT_DIR / "recommendations_sample.csv", index=False)
    return combined


def print_recommendations(result):
    if result.empty:
        print("No recommendations are available for the selected filters.")
        return
    display = result.copy()
    display["similarity_score"] = display["similarity_score"].map(lambda x: f"{x:.3f}")
    print(display.to_string(index=False))


def run_menu(catalog, recommender):
    """Simple interactive command-line menu."""
    while True:
        print("\n=== LIBRARY BOOK RECOMMENDATION SYSTEM ===")
        print("1. Recommend books from an existing book ID")
        print("2. Recommend books from keywords")
        print("3. Search the catalog")
        print("4. Filter the catalog")
        print("5. Show catalog statistics")
        print("6. Exit")
        choice = input("Choose an option (1-6): ").strip()
        try:
            if choice == "1":
                book_id = input("Enter book ID (example B002): ").strip()
                k = int(input("How many recommendations? ").strip())
                print_recommendations(recommender.recommend_for_book(book_id, k))
            elif choice == "2":
                keywords = input("Enter topic keywords: ").strip()
                k = int(input("How many recommendations? ").strip())
                print_recommendations(recommender.recommend_for_keywords(keywords, k))
            elif choice == "3":
                query = input("Enter title/author/category/keyword: ").strip()
                result = catalog.search(query)
                print(result[["book_id", "title", "author", "category"]].to_string(index=False) if not result.empty else "No matching books found.")
            elif choice == "4":
                category = input("Category (blank for all): ").strip() or None
                min_year_text = input("Minimum publication year (blank for all): ").strip()
                max_year_text = input("Maximum publication year (blank for all): ").strip()
                min_rating_text = input("Minimum rating (blank for all): ").strip()
                min_year = int(min_year_text) if min_year_text else None
                max_year = int(max_year_text) if max_year_text else None
                min_rating = float(min_rating_text) if min_rating_text else None
                result = catalog.filter_books(category=category, min_year=min_year,
                                              max_year=max_year, min_rating=min_rating)
                print(result[["book_id", "title", "category", "year", "rating"]].to_string(index=False) if not result.empty else "No books match those filters.")
            elif choice == "5":
                category_summary, rating_stats, _ = catalog.statistics()
                print("\nBooks by category:\n", category_summary.to_string(index=False))
                print("\nRating statistics (NA ratings excluded):", rating_stats)
            elif choice == "6":
                print("Thank you for using the recommender.")
                break
            else:
                print("Please choose a number from 1 to 6.")
        except (ValueError, KeyError) as exc:
            print(f"Input or data error: {exc}")
        except Exception as exc:
            print(f"Unexpected error: {exc}")


def main():
    try:
        catalog = BookCatalog(DATA_FILE)
        catalog.load_data()
        catalog.validate_and_clean()
        print("Catalog loaded successfully.")
        print(f"Raw records: {len(catalog.raw_data)} | Clean records: {len(catalog.books)}")
        print("\nData cleaning log:")
        for issue in catalog.validation_issues:
            print("-", issue)
        recommender = BookRecommender(catalog)
        catalog.create_charts()
        samples = save_sample_recommendations(recommender)
        print(f"\nSaved sample recommendations: {OUTPUT_DIR / 'recommendations_sample.csv'}")
        print(f"Saved charts in: {CHART_DIR}")
        print("\nSample query: B002")
        print_recommendations(recommender.recommend_for_book("B002", k=5))
        run_menu(catalog, recommender)
    except (FileNotFoundError, ValueError) as exc:
        print(f"Could not start application: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
