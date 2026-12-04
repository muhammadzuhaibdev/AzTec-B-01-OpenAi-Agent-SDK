# OpenAI Agents SDK Custom Tools — Gemini API

These examples teach custom tools in the OpenAI Agents SDK while using Google's Gemini model through its OpenAI-compatible endpoint.

## 1. Setup

Python 3.11+ recommended. Open a terminal in this folder:

```bash
python -m venv .venv
```

Windows PowerShell:
```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

macOS/Linux:
```bash
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Open `.env` and add your Gemini API key:
```env
GEMINI_API_KEY=your_actual_gemini_api_key
```

Do not share or upload your real API key.

## 2. Run an example

```bash
python 01_basic_calculator.py
```

Every Python example loads `GEMINI_API_KEY` from `.env`, creates an `AsyncOpenAI` client using Gemini's OpenAI-compatible base URL, and passes `gemini-3.5-flash-lite` through `OpenAIChatCompletionsModel` to the Agent.

## Files
- `01_basic_calculator.py` — one custom tool
- `02_multiple_calculator_tools.py` — multiple tools and tool selection
- `03_student_management.py` — student record lookup
- `04_weather_mock_api.py` — external API pattern with mock data
- `05_product_lookup.py` — product lookup / backend pattern
- `06_manual_function_tool.py` — manually configured FunctionTool
- `07_student_registration.py` — state-changing tool with validation
- `TEACHER_NOTES.md` — classroom notes

## Tool docstring format
Every tool explains:
- **Goal:** What task does it perform, and when should the Agent use it?
- **Arguments:** Explain every parameter, its type, meaning, and constraints.
- **Returns:** Explain the successful result and what happens if no result or an error occurs.

The SDK uses the function name, type hints, and docstring to describe a function tool and its input schema. A docstring guides the model; it does not replace validation inside your function.

## Important
The examples use `@function_tool` from `agents` where applicable. Mock lists are in-memory data, not real databases. Validate inputs, authenticate/authorize users, and require confirmation for sensitive write operations in production.
