from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3
import requests
import pandas as pd
import re

app = FastAPI(title="ChatBio - DeepSeek SQL Assistant")

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "deepseek-r1:latest"
DB_PATH = "lab_data.db"

# ---------- SCHEMA DEFINITION ----------
DB_SCHEMA = """
samples(sample_id, subject_id, sample_type, source)
variants(variant_id, sample_id, gene, clinical_significance)
genes(gene, gene_class)
"""

# ---------- REQUEST MODEL ----------
class QueryRequest(BaseModel):
    question: str
    limit: int = 20

# ---------- UTILITIES ----------
def run_sql(sql: str, limit: int):
    """Execute SQL safely"""
    # Prevent unsafe SQL
    if any(x in sql.lower() for x in ["drop", "delete", "update", "insert"]):
        raise HTTPException(status_code=400, detail="Unsafe SQL detected")

    # Ensure only one LIMIT
    if f"LIMIT {limit}" not in sql.upper():
        sql += f" LIMIT {limit}"

    try:
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query(sql, conn)
        conn.close()
        return df
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"SQL execution error: {e}")

def ask_deepseek(prompt: str) -> str:
    """Call Ollama DeepSeek model and return raw output"""
    data = {"model": MODEL, "prompt": prompt, "stream": False}
    response = requests.post(OLLAMA_URL, json=data)
    if response.status_code != 200:
        raise HTTPException(status_code=500, detail="DeepSeek call failed")
    return response.json()["response"]

def extract_sql(raw_output: str, limit: int) -> str:
    """
    Extract the first valid SQL SELECT statement from DeepSeek output.
    Ignores <think> blocks, explanations, markdown.
    """
    # Remove <think> blocks
    cleaned = re.sub(r"<think>.*?</think>", "", raw_output, flags=re.DOTALL | re.IGNORECASE)
    # Remove markdown code fences
    cleaned = re.sub(r"```.*?```", "", cleaned, flags=re.DOTALL)
    # Remove extra newlines and trim
    cleaned = cleaned.replace("\n", " ").strip()
    
    # Find first SELECT statement
    match = re.search(r"(SELECT\s+.*?)(?:;|$)", cleaned, re.IGNORECASE)
    if match:
        sql = match.group(1).strip()
        # Append LIMIT if not already present
        if f"LIMIT {limit}" not in sql.upper():
            sql += f" LIMIT {limit}"
        return sql
    
    # If no SELECT found, fallback: safe default query
    fallback_sql = f"SELECT sample_id, subject_id, sample_type FROM samples LIMIT {limit}"
    return fallback_sql


# ---------- MAIN ENDPOINT ----------
@app.post("/query")
def query_data(req: QueryRequest):
    # Prompt DeepSeek with exact schema
    prompt = f"""
You are an expert SQL generator.
Given the database schema:

samples(sample_id, subject_id, sample_type, source)
variants(variant_id, sample_id, gene, clinical_significance)
genes(gene, gene_class)

User question: "{req.question}"

Return ONLY a valid SQLite SELECT statement.
- Use only SELECT statements.
- Join tables correctly (samples -> variants -> genes via sample_id and gene).
- Always include LIMIT {req.limit}.
- DO NOT include reasoning, explanations, <think> blocks, or markdown.
- Return plain SQL text ONLY.
"""

    raw_sql_output = ask_deepseek(prompt)
    sql_query = extract_sql(raw_sql_output, req.limit)

    # Extra safety: ensure it starts with SELECT
    if not sql_query.strip().lower().startswith("select"):
        raise HTTPException(status_code=400, detail="DeepSeek did not return a valid SELECT statement")

    # Execute SQL safely
    df = run_sql(sql_query, req.limit)

    # Summarize results
    summary_prompt = f"""
You are a biomedical data summarizer.
User asked: "{req.question}"
Here are the top rows of the result:

{df.head().to_markdown()}

Summarize in one or two sentences what these results mean.
Do not include any SQL or code, only plain text summary.
"""
    summary_raw = ask_deepseek(summary_prompt)
    summary = summary_raw.strip()

    return {
        "question": req.question,
        "sql_generated": sql_query,
        "rows": len(df),
        "preview": df.head(10).to_dict(orient="records"),
        "summary": summary
    }

@app.get("/")
def home():
    return {"message": "Welcome to ChatBio! Use POST /query with {'question': '...'}"}
