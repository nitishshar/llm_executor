# LLM Batch Runner

A generic CLI application for running LLM prompts over tabular or JSON data, row by row or element by element.

## Features

- **Flexible Prompt Definitions**: Load prompts from YAML or JSON files
- **Multiple Data Formats**: Supports CSV, Excel, and JSON input files
- **Template Rendering**: Uses Jinja2 for dynamic prompt templating
- **Provider Agnostic**: Works with OpenAI and OpenAI-compatible APIs
- **Progress Tracking**: Rich progress bars and logging
- **Error Handling**: Retry logic and error reporting
- **Structured Output**: Saves results with metadata to CSV, Excel, or JSON

## Installation

### Using pip

Install the package and its dependencies:

```bash
pip install -e .
```

Or install from requirements file:

```bash
pip install -r requirements.txt
```

For development with testing tools:

```bash
pip install -r requirements.txt -r requirements-dev.txt
```

## Configuration

### Environment Variables

- `LLM_PROVIDER`: LLM provider name (default: "openai")
- `LLM_API_KEY`: API key for the LLM provider
- `LLM_BASE_URL`: Base URL for API calls (optional, for custom providers)
- `LLM_TIMEOUT`: Request timeout in seconds (default: 60.0)

### Prompt Definitions

Create prompt definition files in the `prompt_packs/` directory. Each file should define:

- `id`: Unique identifier
- `name`: Human-readable name
- `description`: Optional description
- `system_prompt`: System prompt for the LLM
- `user_prompt_template`: Optional Jinja2 template for user prompts
- `model`: Model identifier
- `temperature`: Temperature setting (0.0-2.0)
- `max_tokens`: Maximum tokens in response (optional)
- `metadata`: Additional metadata (optional)

Example YAML (`prompt_packs/summarize.yaml`):

```yaml
id: "summarize_text"
name: "Summarize text"
description: "Summarize the input text to one sentence."
system_prompt: |
  You are a helpful assistant that summarizes text into one clear, concise sentence.
user_prompt_template: |
  Please summarize the following text:

  {{ text }}
model: "gpt-4o-mini"
temperature: 0.3
max_tokens: 256
```

## Usage

### List Available Prompts

```bash
llm-batch-runner list-prompts
```

Or with custom prompt packs directory:

```bash
llm-batch-runner list-prompts --prompt-packs-dir ./my_prompts
```

### Show Prompt Details

```bash
llm-batch-runner info summarize_text
```

### Run a Prompt Over Data

Basic usage:

```bash
llm-batch-runner run summarize_text input.csv
```

With custom output file:

```bash
llm-batch-runner run summarize_text input.csv --output results.csv
```

With API key override:

```bash
llm-batch-runner run summarize_text input.csv --api-key sk-...
```

With custom provider:

```bash
llm-batch-runner run summarize_text input.csv \
  --provider generic \
  --base-url https://api.example.com/v1
```

**Note:** If the package is not installed, you can run it as a module:

```bash
python -m llm_batch_runner run summarize_text input.csv
```

## Input Data Formats

### CSV

```csv
text
"This is a sample text to summarize."
"Another text that needs summarization."
```

### Excel

Same structure as CSV, saved as `.xlsx` or `.xls`.

### JSON

**Array of objects:**
```json
[
  {"text": "First text to process"},
  {"text": "Second text to process"}
]
```

**Single object:**
```json
{
  "text": "Text to process"
}
```

**Object with arrays:**
```json
{
  "text": ["First", "Second", "Third"],
  "id": [1, 2, 3]
}
```

## Output Format

The output file contains all original columns/fields plus:

- `llm_response`: The LLM's response text
- `llm_model`: Model used for the response
- `llm_usage`: Token usage information (if available)
- `llm_metadata`: Additional metadata from the LLM response
- `row_index`: Zero-based index of the row
- `prompt_id`: ID of the prompt used

If an error occurs:
- `llm_error`: Error message
- `llm_response`: Empty string

## Examples

### Example 1: Summarize Text from CSV

**input.csv:**
```csv
text
"Machine learning is a subset of artificial intelligence that focuses on algorithms."
"Python is a high-level programming language known for its simplicity."
```

**Command:**
```bash
llm-batch-runner run summarize_text input.csv
```

Or if not installed:

```bash
python -m llm_batch_runner run summarize_text input.csv
```

**output.csv:**
```csv
text,llm_response,llm_model,llm_usage,llm_metadata,row_index,prompt_id
"Machine learning is a subset of artificial intelligence that focuses on algorithms.","Machine learning uses algorithms to enable AI systems to learn from data.",gpt-4o-mini,"{""prompt_tokens"": 25, ""completion_tokens"": 15}",{""finish_reason"": ""stop""},0,summarize_text
...
```

### Example 2: Sentiment Analysis from JSON

**input.json:**
```json
[
  {"text": "I love this product!"},
  {"text": "This is terrible."},
  {"text": "It's okay, nothing special."}
]
```

**Command:**
```bash
llm-batch-runner run sentiment_analysis input.json --output results.json
```

## Template Variables

In your `user_prompt_template`, you can reference any column/field from your input data using Jinja2 syntax:

```yaml
user_prompt_template: |
  Analyze this {{ language }} text:
  
  {{ text }}
  
  Context: {{ context }}
```

All columns from your input data are available as template variables.

## Project Structure

```
llm-batch-runner/
├── llm_batch_runner/
│   ├── __init__.py
│   ├── cli.py          # Typer CLI entrypoint
│   ├── config.py       # Configuration models
│   ├── prompts.py       # Prompt definition loading
│   ├── llm_client.py   # LLM client implementations
│   ├── data_loader.py  # Data loading/saving
│   ├── runner.py        # Core orchestration
│   ├── templates.py     # Jinja2 templating
│   └── types.py         # Shared types
├── prompt_packs/        # Prompt definition files
├── tests/               # Test files
├── pyproject.toml       # Poetry configuration
└── README.md
```

## Development

### Running Tests

```bash
pytest
```

### Code Formatting

```bash
black llm_batch_runner
ruff check llm_batch_runner
```

## License

MIT

