FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY pull_enriched_data.py .

CMD ["python", "pull_enriched_data.py", "--subscription", "projects/portfolio-504111/subscriptions/Transactions-Enriched-sub", "--endpoint", "http://backend:8000/transactions/create"]