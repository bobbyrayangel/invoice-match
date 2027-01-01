# 1. START: a small Linux box that already has Python
FROM python:3.13-slim

# 2. FOLDER: work inside /app in the box
WORKDIR /app

# 3. PACKAGES: copy the package list, then install from it
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. CODE AND DATA: copy only the files that the app needs
COPY api.py match.py ./
COPY pos.csv invoices.csv receipts.csv ./

# 5. START THE APP: 0.0.0.0 lets calls from outside the box come in
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8080"]