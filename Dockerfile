FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY .env .
COPY dory_bot.py .
COPY nemo_bot.py .
COPY database.py .

CMD ["python", "dory_bot.py"]
