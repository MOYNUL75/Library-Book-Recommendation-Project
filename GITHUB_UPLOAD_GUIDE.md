# GitHub Upload and Project Demonstration Guide

## 1. Create the repository
1. Sign in to GitHub.
2. Select **New repository**.
3. Repository name: `library-book-recommendation-project`
4. Add a short description: `CSC5013 Project D – Content-based Library Book Recommendation Prototype`.
5. Choose **Public** if your instructor needs to view it without signing in, or **Private** if instructed.
6. Do not initialize with another README because this project already contains one.
7. Create the repository.

## 2. Upload the project
1. Extract the ZIP file on your computer.
2. Open the extracted project folder.
3. On GitHub, choose **Add file → Upload files**.
4. Drag the project files and folders into the upload area. Upload the contents of the project folder, not the ZIP archive itself.
5. Ensure `main.py`, `data/`, `tests/`, `outputs/`, `report/`, `docs/`, `README.md` and `requirements.txt` are visible.
6. Add a commit message such as `Add complete Project D library recommender`.
7. Select **Commit changes**.

Alternatively, use Git from a terminal:
```bash
git init
git add .
git commit -m "Add Project D library book recommendation prototype"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/library-book-recommendation-project.git
git push -u origin main
```
Replace `YOUR-USERNAME` with your GitHub username and use the repository URL GitHub gives you.

## 3. Run the project locally
Install Python 3.10 or newer, then run:
```bash
python -m pip install -r requirements.txt
python main.py
```

Run tests:
```bash
python -m unittest discover -s tests -v
```

Optional TF-IDF extension dependencies are listed separately:
```bash
python -m pip install -r requirements-optional.txt
```
The current baseline application does not require scikit-learn.

## 4. Suggested live demonstration (3–5 minutes)
1. Explain the problem and show the `books.csv` dataset.
2. Run `python main.py` and point out the cleaning log (50 raw rows, 48 clean records).
3. Select menu option 1 and recommend books from ID `B002`.
4. Select menu option 2 and enter `climate environment`.
5. Select menu option 3 to search the catalog.
6. Select menu option 4 to filter by category, year and rating.
7. Select menu option 5 to show statistics.
8. Open the two PNG charts and explain their axes.
9. Run the unit tests and show the passing test summary.
10. Explain the Jaccard formula and one limitation.

## 5. Before presenting
- Make sure the repository URL is accessible to your instructor.
- Open the GitHub repository in a browser and confirm all folders were uploaded.
- Run the project from a fresh terminal.
- Do not upload virtual environments, `__pycache__` folders, private data or credentials.
- Be ready to explain the code; do not rely only on reading the README.
- The book records are synthetic sample data and are not actual library holdings.
