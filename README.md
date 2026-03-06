# FinSight – Personal Finance Dashboard

FinSight is a full-stack web application that analyzes bank statement CSV files and provides clear financial insights through interactive charts and summaries.

The application helps users understand their spending patterns by automatically categorizing transactions and visualizing financial data.

---

## Features

- Upload bank statement CSV files
- Automatic transaction categorization
- Spending insights and financial summaries
- Interactive charts and visualizations
- Searchable and filterable transaction table
- Clean web interface

---

## Technologies Used

Backend:
- Python
- FastAPI
- Pandas

Frontend:
- Jinja2
- Chart.js
- HTML / CSS / JavaScript

Database:
- SQLite

---

## How It Works

1. The user uploads a CSV bank statement.
2. Transactions are parsed using **Pandas**.
3. Each transaction is categorized using keyword matching.
4. Financial statistics are calculated:
   - total income
   - total expenses
   - savings rate
5. Data is visualized using **Chart.js**.

---

## Example Insights

FinSight generates visualizations such as:

- Spending by category
- Income vs expenses
- Spending trends over time

---

## Project Structure

```
app.py                # FastAPI application
templates/            # HTML templates
static/               # CSS and frontend assets
data/                 # parsed financial data
```

---

## Running the Project

1. Install dependencies

```
pip install -r requirements.txt
```

2. Run the application

```
python app.py
```

3. Open the browser

```
http://localhost:8000
```

---

## Author

Georgios Tsipis  
BSc Computer Science 
