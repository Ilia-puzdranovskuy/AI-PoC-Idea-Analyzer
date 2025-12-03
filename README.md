# AI PoC Idea Analyzer

## How to Run

### Requirements

- Python >= 3.13
- Poetry (for dependency management)

### Setup Steps

1. Install dependencies:
```bash
poetry install
```

2. Configure environment variables:
```bash
export AI_API_KEY="your-openai-api-key"
export AI_MODEL="gpt-4"  # optional, defaults to "gpt-5.1"
```

3. Run the application:
```bash
poetry run python main.py
```

The application will be available at: `http://localhost:8000`

### API Documentation

Once the application is running, you can access the interactive API documentation:

- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)

## Input Data Example

### API Endpoint

**POST** `/`

### Request Parameters

- `constraints` (Form): JSON string with constraints
- `files` (File): List of files (PDF, TXT) containing PoC idea descriptions

### Example constraints

```json
{"budget":150000, "team": 8}
```

### Supported File Formats

Supported formats:
- **PDF** (.pdf)
- **TXT** (.txt)

Files should contain PoC idea descriptions for analysis.