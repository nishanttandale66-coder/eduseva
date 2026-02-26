# Smart Donation & Resource Management System

Full-stack Flask web app to connect donors (families, events, individuals) with organizations
(orphanages, old-age homes, NGOs) and volunteers, with analytics powered by NumPy.

## Tech Stack

- Backend: Python, Flask, sqlite3, NumPy
- Frontend: HTML, CSS, JavaScript, Chart.js (via CDN)

## Setup Instructions

1. Open a terminal in this folder:

   ```bash
   cd smart-donation
   ```

2. (Optional but recommended) Create and activate a virtual environment:

   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Initialize the SQLite database:

   ```bash
   python init_db.py
   ```

5. Run the Flask app:

   ```bash
   python app.py
   ```

6. Open the app in your browser:

   - Visit `http://127.0.0.1:5000/`

## Usage Notes

- Register a user with role **admin** to access the admin dashboard (`/admin`).
- Use the **Donate** page for donors, **Organizations** page for organization registration,
  and **Volunteer** page to register volunteers.
- The admin dashboard shows total donations, average daily donations, most common category,
  and total beneficiaries served, plus trend and category charts.

