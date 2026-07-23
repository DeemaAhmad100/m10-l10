FROM python:3.11-slim

WORKDIR /app

# Install dependencies first for cache
COPY api/requirements.txt ./requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

# Install spaCy model required by /extract
RUN python -m spacy download en_core_web_sm

# Copy project files
COPY . .

EXPOSE 8000

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]