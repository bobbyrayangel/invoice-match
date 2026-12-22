from fastapi import FastAPI
from match import run_match
app = FastAPI()

@app.get("/match")
def match(status: str | None = None):
    df = run_match()
    if status:
        df = df[df["status"] == status.upper()]
        print(df.columns)
    return df.to_dict(orient="records")
