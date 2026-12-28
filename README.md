# Reliable JSON Model Output

A small Python example showing how to make model output safe for application code.

## What it does

1. Sends a request using OpenAI Structured Outputs with a strict JSON Schema.
2. Parses the response as JSON.
3. Validates it against a strict Pydantic model.
4. If parsing or validation fails, sends a repair request with the error and previous output.
5. After the retry limit, raises `ModelOutputError`. Invalid data is never returned.

## Data contract

The output must contain exactly these fields:

| Field | Type | Rules |
|---|---|---|
| `title` | string | 1-120 characters |
| `description` | string | 1-500 characters |
| `priority` | string enum | `low`, `medium`, or `high` |
| `due_date` | string or null | ISO date `YYYY-MM-DD` |
| `tags` | array of strings | At most 8; each tag 1-30 characters |
| `estimated_minutes` | integer | 1-1440 |

Unknown fields are rejected. Strict validation prevents values such as `"90"` from being accepted as an integer.

## Requirements

- Python 3.10+
- An OpenAI API key

## Run it

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

Set your API key:

```powershell
# Windows PowerShell
$env:OPENAI_API_KEY="your_api_key_here"
```

```bash
# macOS/Linux
export OPENAI_API_KEY="your_api_key_here"
```

Run:

```bash
python main.py
```

## Run the tests

The tests use a fake model client, so they do not need an API key or network access.

```bash
python -m unittest -v
```

## Retry and repair decision

The default is one initial generation plus two repair attempts. Each repair includes the validation error and the previous response, while still requesting schema-constrained JSON. If all attempts fail, the program raises an explicit error. This is safer than returning a guessed fallback object that could mislead downstream code.

## What changed the result most

- **Strict schema output** reduces formatting and field-shape errors at generation time.
- **Pydantic validation** catches semantic/type problems that JSON parsing alone cannot catch.
- **Repair with the exact validation error** gives the model actionable feedback.
- **Fail closed** ensures callers receive a `TaskItem` or an exception, never unchecked model text.

## Project structure

```text
reliable-json-model-output/
├── main.py
├── schemas.py
├── generator.py
├── test_main.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```
