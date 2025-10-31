FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt && pip install flake8 pytest

COPY . .

ENV USE_LLM=false
CMD ["python", "src/main.py", "--data", "./data", "--use-llm", "false"]
