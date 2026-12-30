# ==========================================================
# 1. SETUP: file paths and settings
# ==========================================================
from pathlib import Path
import re                       # finds and replaces text patterns
import pandas as pd

script_dir = Path(__file__).resolve().parent
pos_path = script_dir / "pos.csv"
inv_path = script_dir / "invoices.csv"
rec_path = script_dir / "receipts.csv"

TOL = 0.01  # price tolerance

def normalize_header(h):
    """Change ' PO Number ' or 'PO-Number' to 'po_number'."""
    return re.sub(r"[^a-z0-9]+", "_", h.strip().lower()).strip("_")

def load_csv(path, required):
    """Read one CSV file, clean its headers, and check its columns."""
        # Accept plain text or a Path: always turn it into a Path
    path = Path(path)  # whether you pass a plain text string ("pos.csv") or a Path object, it is converted into a Path object so it works reliably.
        # Stop early if the file is not there.
    # Show only the file name, not the full folder path.
    if not path.exists():
        raise FileNotFoundError(f"{path.name}: file not found")
    df = pd.read_csv(path)
    df.columns = [normalize_header(c) for c in df.columns]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"{path.name}: missing column(s): {', '.join(missing)}. "
                         f"Found: {', '.join(df.columns)}.")
    return df

def run_match(pos_file = pos_path, inv_file = inv_path, rec_file = rec_path):   # Main matching function using the given PO file name and folder path.

    # ==========================================================
    # 2. LOAD: read the 3 files
    # ==========================================================
    pos  = load_csv(pos_file, ["po_number", "vendor", "unit_price"])
    inv  = load_csv(inv_file, ["invoice_number", "vendor", "po_number",
                               "qty_billed", "unit_price", "invoice_total"])
    rcpt = load_csv(rec_file, ["po_number", "qty_received"])

    inv["row_id"] = inv.index      # ID for each invoice row

    # ==========================================================
    # 3. MATCH: join POs to invoices
    # ==========================================================
    merged = pos.merge(inv, on="po_number", how="outer",
                    suffixes=("_po", "_inv"), indicator=True)

    both       = merged[merged["_merge"] == "both"]        # PO + invoice
    no_po      = merged[merged["_merge"] == "right_only"]  # invoice, no PO
    not_billed = merged[merged["_merge"] == "left_only"]   # PO, no invoice
    missing    = merged[merged["_merge"] != "both"]        # all unmatched

   
    # ==========================================================
    # 4. CHECKS: find the problems
    # ==========================================================
    # 4a. Price: PO price vs invoice price
    price_diff = both[(both["unit_price_po"] - both["unit_price_inv"]).abs() > TOL]

    # 4b. Vendor: invoice vendor is not the PO vendor
    vendor_diff = both[both["vendor_po"] != both["vendor_inv"]]

    # 4c. Receipt: PO has no receipt
    no_receipt = both[~both["po_number"].isin(rcpt["po_number"])]

    # 4d. Duplicates: same vendor + invoice number
    dupes = inv[inv.duplicated(subset=["vendor", "invoice_number"], keep="first")]

    # 4e. Quantity: billed more than received
    bad_ids   = set(no_po["row_id"].dropna()) | set(vendor_diff["row_id"].dropna())
    inv_clean = (inv[~inv["row_id"].isin(bad_ids)]
                .drop_duplicates(subset=["vendor", "invoice_number"]))

    billed_sum = inv_clean.groupby("po_number", as_index=False)["qty_billed"].sum()
    rcpt_sum   = rcpt.groupby("po_number", as_index=False)["qty_received"].sum()
    qty_check  = billed_sum.merge(rcpt_sum, on="po_number", how="left")
    qty_diff   = qty_check[qty_check["qty_billed"] > qty_check["qty_received"]]

    # 4f. Total: qty * price vs invoice_total
    inv["calc_total"] = inv["qty_billed"] * inv["unit_price"]
    total_diff = inv[(inv["calc_total"] - inv["invoice_total"]).abs() > TOL]

    # ==========================================================
    # 5. FLAG: give each invoice its reasons and a status
    # ==========================================================
    reasons = {i: [] for i in inv.index}

    def flag(df, reason):
        for rid in df["row_id"].dropna().astype(int).unique():
            reasons[rid].append(reason)

    flag(no_po,       "NO PO")
    flag(dupes,       "DUPLICATE")
    flag(price_diff,  "PRICE")
    flag(no_receipt,  "NO RECEIPT")
    flag(vendor_diff, "VENDOR")
    flag(inv[inv["po_number"].isin(qty_diff["po_number"])], "QTY")
    flag(total_diff, "TOTAL")

    inv["reasons"] = inv["row_id"].map(lambda r: ", ".join(reasons[r]))
    inv["status"]  = inv["reasons"].map(lambda r: "HOLD" if r else "OK")

    # ==========================================================
    # 6. REPORT: print the results
    # ==========================================================

    # 6a. Final result.  (its printing everything but we will seperate these later when we build the fastapi endpoint)
    #print(inv[["invoice_number", "vendor", "po_number", "status", "reasons"]])
    #print("HELD:", (inv["status"] == "HOLD").sum(), "of", len(inv))
    #print(total_diff[["invoice_number", "qty_billed", "unit_price", "calc_total", "invoice_total"]])
       # ==========================================================
    # 7. RETURN: add the amounts, so Claude can explain with numbers
    # ==========================================================
    # 7a. Look up the PO values for each invoice 
    po_info = pos.set_index("po_number")
    
    inv["po_vendor"]    = inv["po_number"].map(po_info["vendor"])
    inv["po_price"]     = inv["po_number"].map(po_info["unit_price"])
    inv["qty_received"] = inv["po_number"].map(rcpt_sum.set_index("po_number")["qty_received"])
    inv["po_qty_billed"] = inv["po_number"].map(billed_sum.set_index("po_number")["qty_billed"])
    inv["overcharge"] = ((inv["unit_price"] - inv["po_price"]) * inv["qty_billed"]).round(2)

    # 7b. Choose the columns to send back
    result = inv[["invoice_number", "vendor", "po_number", "status", "reasons", "po_vendor", "po_price", "unit_price", "qty_billed", "qty_received", "po_qty_billed", "calc_total", "invoice_total", "overcharge"]].copy()
   
    # 7c. Empty values (NaN) break JSON, so change them to None (null)
    return result.astype(object).where(result.notna(), None)

if __name__ == "__main__":
    print(run_match())  # for testing, run the match and print the result

          


