FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 「COPY . .」をやめ、アプリ実行に必要なファイルだけを明示的にコピーする
COPY app.py game.py db.py ./
COPY templates/ ./templates/

EXPOSE 5000

CMD ["python", "app.py"]

