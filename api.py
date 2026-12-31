# ============================================================
# SECTION 1: IMPORTS - bring in the tools we need
# ============================================================
import os                                     # reads secret values from the environment
from pathlib import Path                      # builds file paths
import json                                   # turns Python data into JSON text
import anthropic                              # talks to Claude
from dotenv import load_dotenv                # reads the .env file
from fastapi import FastAPI, Header, HTTPException    # makes the web API
from match import run_match                   # YOUR invoice checker

# ============================================================
# SECTION 2: SETUP - runs one time, when the server starts
# ============================================================
                  
load_dotenv(Path(__file__).parent / "RAG" / ".env")   # load the API key
APP_KEY = os.getenv("APP_KEY")                        # the secret password for /explain
client = anthropic.Anthropic()                        # connection to Claude
app = FastAPI()                                       # the web app

# ============================================================
# SECTION 3: /match - show the invoices
# Try: /match   or   /match?status=hold
# ============================================================
@app.get("/match")
def match(status: str | None = None, x_app_key: str | None = Header(default=None)):
       # LOGIN: no password on the server, or a wrong password from the user? Stop here
        
    if not APP_KEY or x_app_key != APP_KEY:
            raise HTTPException(status_code=401, detail="Wrong or missing key")
    # Check all invoices. If a CSV file is bad, send a clear error
    try:
        df = run_match()               #check all the invoices 
    except (ValueError, FileNotFoundError) as ex:                 # the error type from load_csv
        raise HTTPException(status_code=500, detail=str(ex))  # stop and send the error

    if status:                                # did the user ask for a status?
        # Only OK and HOLD exist. Any other word is a mistake by the user
        if status.upper() not in ["OK", "HOLD"]:
            raise HTTPException(status_code=400, detail="status must be ok or hold")
        df = df[df["status"] == status.upper()]   # keep only those rows                                        
    return df.to_dict(orient="records")       # send back as


# ============================================================
# SECTION 4: /explain - Claude explains ONE held invoice
# Try: /explain/INV-7781
# ============================================================
@app.get("/explain/{invoice_number}")
def explain(invoice_number: str, x_app_key: str | None = Header(default=None)):            # the value comes from the URL
        # LOGIN: no password on the server, or a wrong password from the user? Stop here
    if not APP_KEY or x_app_key != APP_KEY:
        raise HTTPException(status_code=401, detail="Wrong or missing key")
    try:    # STEP A: find the invoice
        df = run_match()   
        rows = df[df["invoice_number"] == invoice_number.upper()]
    except (ValueError, FileNotFoundError) as ex:                # the error type from load_csv
        raise HTTPException(status_code=500, detail=str(ex)) #stop and send the error

    # STEP B: not found? Stop and send a 404 error
    if rows.empty:
        raise HTTPException(status_code=404, detail="Invoice not found")

    # STEP C: not on hold? Stop here. No Claude call, no cost
    held = rows[rows["status"] == "HOLD"]
    if held.empty:
        return {"invoice_number": invoice_number.upper(), "explanation": "This invoice is not on hold."}

    # STEP D: turn the rows into JSON text, so Claude can read them
    data = json.dumps(held.to_dict(orient="records"), default=str)

    # STEP E: ask Claude. If the call fails, send a clear error
    try:
                msg = client.messages.create(
            model="claude-haiku-5-5",
            max_tokens=2000,
            system=(
                "You are an AP clerk. Explain in 2 sentences. "
                "Sentence 1: why the invoice is on hold, based on the 'reasons' field. Also include the po_number and invoice_number and vendor "
                "Sentence 2:  what the AP clerk must check next.  "
                " Do not mention checks that passed.  "
                " If you dont know, say 'I don't know'. "
                " Do not make up information. "
            ),
            messages=[{
                "role": "user",
                "content": data,
            }],
        )
        
    except anthropic.APIError as ex:
        print("Claude error:", ex)            # details for you, in the terminal
        raise HTTPException(status_code=502, detail="Claude is not available")

    # show the token counts in the terminal
    print("input tokens:", msg.usage.input_tokens)
    print("output tokens:", msg.usage.output_tokens)
    print("TOTAL tokens:", msg.usage.input_tokens + msg.usage.output_tokens)
    print("stop reason:", msg.stop_reason)

    if msg.stop_reason != "end_turn":
        raise HTTPException(status_code=502, detail=msg.stop_reason)

    # STEP F: take the text from the reply and send it back
    text = "".join(b.text for b in msg.content if b.type == "text")
    return {"invoice_number": invoice_number.upper(), "explanation": text}
