# Library Book Recommendation Prototype (Project D)

**Student:** Md Moynul Islam  
**Student ID:** 26-93961-1  
**Course:** CSC5013 – Foundation in Computer Programming  
**Instructor:** Dr. Mohammad Rabiul Islam  
**Project Set:** D – Library Book Recommendation Prototype  
**Domain:** Information Systems / Introductory Machine Learning

## Project overview
This is a local command-line, content-based book recommendation prototype for an academic library. A user can select a book ID or enter topic keywords. The application compares terms from book titles, categories and keywords, then ranks similar books and explains each recommendation using shared terms and a similarity score.

The project does **not** use private borrowing histories or personal user data.

## Main features
- Load book records from a CSV file using Pandas.
- Validate required columns and handle missing or malformed files.
- Clean missing values and remove duplicate book IDs and normalized titles.
- Search by title, author, category or keyword.
- Recommend books from a selected book ID or user-entered keywords.
- Exclude the selected book from its own recommendation results.
- Filter by category, publication-year range and minimum rating.
- Calculate category summaries and rating statistics using Pandas and NumPy.
- Generate two Matplotlib charts.
- Save sample recommendation results to CSV.
- Handle invalid inputs with clear error messages.

## Recommendation method
The baseline uses Jaccard similarity between two sets of unique terms:

```text
Jaccard similarity = |Query terms ∩ Book terms| / |Query terms ∪ Book terms|
```

A score ranges from 0 to 1. A higher score indicates more shared terms. Results are ordered by similarity score, then available rating, then title. If there is no keyword overlap, a clearly labelled fallback returns the highest-rated books in the filtered catalog.

This is a transparent keyword-based baseline, not a semantic AI model.

## Dataset
`data/books.csv` contains 50 synthetic rows across seven academic categories. It deliberately includes missing keyword/rating fields, a duplicate ID and a duplicate title to demonstrate data cleaning. The cleaning process retains 48 unique records.

Columns:
- `book_id`
- `title`
- `author`
- `category`
- `keywords`
- `year`
- `rating`

All book records and ratings are synthetic examples created for this coursework; they are not real library holdings or real user reviews.

## Project structure
```text
Project_D_Library_Book_Recommendation/
├── main.py
├── requirements.txt
├── requirements-optional.txt
├── README.md
├── GITHUB_UPLOAD_GUIDE.md
├── LICENSE
├── AI_AND_DATA_ACKNOWLEDGEMENT.txt
├── VIVA_PREPARATION.md
├── data/
│   └── books.csv
├── outputs/
│   ├── recommendations_sample.csv
│   └── charts/
│       ├── books_by_category.png
│       └── ratings_by_year.png
├── tests/
│   └── test_project.py
├── report/
│   └── Project_D_Report.pdf
└── docs/
    └── Full_Project_Explanation_and_Viva_Guide.docx
```

## Requirements
- Python 3.10 or newer
- pandas
- numpy
- matplotlib

## Installation and run
Open a terminal in the project folder:

```bash
python -m pip install -r requirements.txt
python main.py
```

On Windows, if `python` is not recognized, try `py` instead.

## Command-line menu
1. Recommend books from an existing book ID.
2. Recommend books from user-entered keywords.
3. Search the catalog.
4. Filter by category, publication-year range and minimum rating.
5. Display category and rating statistics.
6. Exit.

Example queries:
- Book ID: `B002`
- Keywords: `climate environment`

## Outputs
- `outputs/recommendations_sample.csv` – recommendations from three example queries.
- `outputs/charts/books_by_category.png` – number of books by category.
- `outputs/charts/ratings_by_year.png` – individual ratings and average rating by publication year.
- `report/Project_D_Report.pdf` – short formal project report.
- `docs/Full_Project_Explanation_and_Viva_Guide.docx` – detailed code walkthrough and viva preparation.

The application regenerates the sample recommendations and charts when it runs.

## Testing
Run:
```bash
python -m unittest discover -s tests -v
```

The tests cover:
- Unknown book ID.
- Empty keyword query.
- Duplicate IDs and titles.
- Missing keyword handling.
- `k` larger than the catalog size.
- Exclusion of the query book.

## Optional extension
`requirements-optional.txt` lists scikit-learn for a possible TF-IDF/cosine-similarity comparison. The required baseline does not depend on scikit-learn.

## Limitations
- The dataset is small and synthetic.
- Exact keyword matching does not understand synonyms or context.
- Category terms contribute to similarity scores.
- Ratings are illustrative and may be missing.
- The fallback is rating-based and is explicitly labelled; it is not a keyword-similarity match.

## Academic integrity and acknowledgement
Generative AI assistance was used to help draft and organize code and documentation. The student should review, execute, understand, adapt and disclose this assistance in accordance with the instructor's policy. Third-party libraries used by the baseline are Python, Pandas, NumPy and Matplotlib. No private borrowing histories or confidential user/customer data are included.

## GitHub
See [`GITHUB_UPLOAD_GUIDE.md`](GITHUB_UPLOAD_GUIDE.md) for repository upload steps and a 3–5 minute demonstration plan.
