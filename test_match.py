from match import run_match

def test_overcharge():
    # 1. Run your match function
    df = run_match()
    row = df[df["invoice_number"] == "INV-7781"]
    assert row["overcharge"].iloc[0] == 125.00

def test_status():
    # 1. Run your match function
    df = run_match()
    # 2. Keep only the row for OVB-209
    row = df[df["invoice_number"] == "OVB-209"]
    # 3. Check the status
    assert row["status"].iloc[0] == "HOLD"
    # 4. Check the reason
    assert row["reasons"].iloc[0] == "QTY"
   
   
