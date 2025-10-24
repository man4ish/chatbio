
# ChatBio - DeepSeek SQL Assistant

ChatBio is a FastAPI application that provides a natural language interface to your lab's data warehouse.  
It uses the **DeepSeek model via Ollama** to translate biomedical questions into SQL queries and summarize results.

## Features

- Ask questions in plain English about lab samples and variants.
- Automatically generates **safe SQL queries**.
- Summarizes results in plain text.
- Uses SQLite backend for sample data.

## Project Structure

```

ChatBio/
│
├─ chatbio.py          # FastAPI server
├─ lab_data.db         # SQLite DB (keep out of repo if large/sensitive)
├─ requirements.txt    # Python dependencies
├─ README.md           # Project overview
├─ .gitignore          # Files to ignore
└─ data/               # Optional folder for sample data SQL scripts
└─ sample_data.sql

````

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/ChatBio.git
cd ChatBio
````

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Start the FastAPI server

```bash
uvicorn chatbio:app --reload
```

The API will run on `http://127.0.0.1:8000`.

### 4. Test the API

Send a POST request to `/query` with a JSON body containing your question:

```bash
curl -X POST "http://127.0.0.1:8000/query" \
     -H "Content-Type: application/json" \
     -d '{"question": "Show all exome samples with pathogenic variants in DNA repair genes"}'
```

### 5. Optional: Initialize SQLite database

If you don’t want to push `lab_data.db`, you can recreate it using:

```bash
sqlite3 lab_data.db < data/sample_data.sql
```

---

## Notes

* Ensure the **Ollama API** is running locally (`http://localhost:11434`) with the `deepseek-r1:latest` model installed.
* The fallback SQL ensures safe execution even if DeepSeek fails to generate valid SQL.
* All queries are restricted to **SELECT statements** to prevent accidental data modification.

