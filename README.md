Invoice Match
This is a project I am building to practice Python and AI methodologies.
It checks invoices before they get paid. If something looks wrong, it puts the invoice on HOLD and says why.

What it does
The program compares three files:

• Purchase orders: what was ordered, and the price
• Receipts: what showed up
• Invoices: what the vendor wants to be paid

If they do not match, the invoice goes on hold. Then Claude can explain the problem in plain English.
My code decides what goes on hold. Claude only explains it.

Reasons for a hold

• NO PO: the PO number does not exist
• DUPLICATE: the same invoice was sent twice
• PRICE: the price is different from the PO
• NO RECEIPT: nothing shows that the order arrived
• VENDOR: the wrong vendor is on the invoice
• QTY: billed for more than what arrived
• TOTAL: the math on the invoice is wrong

Tools I used

• Python: the main language
• pandas: reads and compares the CSV files
• FastAPI: lets me see the results in a browser
• Claude API: explains the held invoices
• pytest: tests my code and starts my EVALS and CI/CD work.

My functions

In match.py:

• normalize_header() cleans up the column names
• load_csv() reads a file and gives an error if a column is missing
• run_match() does all the checks

In api.py:

• match() shows the invoices
• explain() asks Claude why an invoice is on hold

In test_match.py:

• test_overcharge() checks that the overcharge amount is right
• test_status() checks that a bad quantity goes on hold
• test_two_invoices_one_po() checks two invoices that look fine alone but bill too much together

How to run it

Set it up (Mac):

python3 -m venv .venv
source .venv/bin/activate
pip install pandas fastapi uvicorn anthropic python-dotenv
pip install pytest

Run the checks:

python match.py

Run the tests:

python -m pytest test_match.py

Start the API:

uvicorn api:app --reload
Then open http://127.0.0.1:8000/docs#/default in a browser.
To use /explain, you need your own Claude API key. Put it in a file at RAG/.env:
ANTHROPIC_API_KEY=your-key-here
APP_KEY =make-your-own-password   # the secret password for /explain
/match and /explain need this key, in the x-app-key box.

What I want to do next

• Write more tests and automate them with pytest in a CI/CD pipeline
• Add better error messages 
• Put it online
• Test how good Claude's explanations are
