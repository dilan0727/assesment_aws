param(
    [string]$Question = "What is the total amount of office space Amazon owned in North America in 2024?"
)

$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $repoRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $python)) {
    throw "Python virtual environment not found at $python"
}

$env:PYTHONPATH = $repoRoot
$env:LLM_PROVIDER = "local"
$env:COGNITO_AUTH_DISABLED = "true"
$env:DOCS_DIR = Join-Path $repoRoot "base de conocimiento"
$env:QUESTION = $Question

@"
import os
from fastapi.testclient import TestClient
from app.main import app

question = os.environ["QUESTION"]
client = TestClient(app)

print("=== HEALTH ===")
print(client.get("/health").json())
print()

print("=== QUESTION ===")
print(question)
print()

print("=== STREAM ===")
response = client.post("/chat/stream", json={"query": question})
print(response.text)
"@ | & $python -
