from pathlib import Path
from dotenv import load_dotenv
import anthropic
import json
from match import run_match

load_dotenv(Path(__file__).parent / "RAG" / ".env")
client = anthropic.Anthropic()

df = run_match()
row = df[df["status"] == "HOLD"].iloc[0]
row_json = json.dumps(row.to_dict(), default=str)

msg = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=300,
    messages=[{
        "role": "user",
        "content": "You are an AP clerk. Explain in 2 sentences why this invoice is on hold. Use only the data below.\n\n" + row_json,
    }],
)

block = msg.content[0]
if block.type == "text":
    print(row_json)
    print(block.text)