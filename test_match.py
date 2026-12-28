from match import run_match, normalize_header

def test_overcharge():
    # 1. Run your match function
    df = run_match()
    
    # 2. Keep only the row for INV-7781
    row = df[df["invoice_number"] == "INV-7781"]

    # 2a. Check the overcharge amount
    assert row["overcharge"].iloc[0] == 125.00

    # 3. Check the status
    assert row["status"].iloc[0] == "HOLD"

    # 4. Check the reason
    assert row["reasons"].iloc[0] == "PRICE"    


def test_status():
    # 1. Run your match function
    df = run_match()

    # 2. Keep only the row for OVB-209
    row = df[df["invoice_number"] == "OVB-209"]
    
    # 3. Check the status
    assert row["status"].iloc[0] == "HOLD"
    
    # 4. Check the reason
    assert row["reasons"].iloc[0] == "QTY"

def test_two_invoices_one_po():
    
    # 1. Run the match on the small test files, not the real ones
    df = run_match("test_data/pos.csv", "test_data/invoices.csv", "test_data/receipts.csv")

    # 2. Keep only the row for invoice A-1
    row = df[df["invoice_number"] == "A-1"]

    # 3. The invoice must be stopped
    assert row["status"].iloc[0] == "HOLD"

    # 4. The reason must be the quantity check
    assert row["reasons"].iloc[0] == "QTY"

    # 5. match.py already added both invoices (60 + 60 units).
    #    Each row shows that PO total, so we read it from the first row.
    assert row["po_qty_billed"].iloc[0] == 120

    # At the bottom of the file, with no spaces before "def"

def test_normalize_header():
    # Messy text goes in, clean text must come out
    assert normalize_header(" PO Number ") == normalize_header("PO-Number") == "po_number"

   

