# Follow the Money: SA Procurement Dashboard

A data pipeline and web dashboard designed to analyze public procurement data from the South African National Treasury's eTenders portal. 

**[Click here to view the live dashboard](https://follow-the-money-yb3v.sonrender.com)**

## The Problem
South Africa publishes massive amounts of public spending data, but it is often locked in messy JSON files and official portals that are difficult for normal citizens or journalists to read. Furthermore, a massive amount of data is missing or delayed (for example, the Free State dataset for Jan–Jul 2026 has a 0% published award rate, meaning we can see what was tendered, but not who won).

## The Solution
This project extracts, cleans, and visualizes raw OCDS (Open Contracting Data Standard) releases. It allows users to filter by province to see exactly what government departments and municipalities are buying, and how much data is actually being reported.

## Tech Stack
- **Data Analysis & Cleaning:** Python, Pandas
- **Backend/API:** Flask (Python)
- **Frontend:** HTML, CSS, JavaScript (Chart.js)

## How It Works
1. **Data Pipeline (`build_tables.py`, `free_state.py`):** 
   - Extracts data from raw JSON files.
   - Deduplicates tenders and cleans up missing values.
   - Extracts provinces based on buyer names.
2. **Backend (`app.py`):** 
   - Flask loads the cleaned CSV file once into memory to ensure high performance.
   - It filters the data based on a user's province selection and passes it to the frontend using Jinja templating.
3. **Frontend (`index.html`):** 
   - Dynamically renders charts (Top Buyers, Tender Categories) and a data table.

## How to Run Locally
1. Clone this repository.
2. Ensure you have Python installed.
3. Install the required libraries:
   ```bash
   pip install pandas flask