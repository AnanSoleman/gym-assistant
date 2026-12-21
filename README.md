# Gym Booking Assistant

An AI assistant for a gym (Pulse Fitness Center, a fictional gym). It answers members' questions from the gym's own documents, and later it will book classes and personal training sessions in the real timetable, in Arabic or English.

Built step by step in the course *AI Engineering with Python* (Program 1).

## Status

| Session | What was built |
| --- | --- |
| 1 | Talking to an LLM from Python, and why a plain model is not enough |
| 2 | RFC, project structure (layers), settings, logging, LLM provider, answer service |
| 3+ | API, document upload, database, search, booking, agent (coming next) |

## Requirements

- Python 3.11 or newer
- [uv](https://docs.astral.sh/uv/)
- A free Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey)

## Setup

1. Install the dependencies:

   ```bash
   uv sync
   ```

2. Create your settings file. Copy `.env.example` to `.env`:

   ```bash
   copy .env.example .env      # Windows
   cp .env.example .env        # Mac / Linux
   ```

3. Open `.env` and put your own API key in `LLM_API_KEY`. Never commit this file.

## Run

From the project folder (the one with `pyproject.toml`):

```bash
uv run python -m app.main
```

Then ask a question, for example:

```
> Is Coach Sara teaching Yoga on Thursday, and how much is the monthly membership?
```

Press Enter on an empty line to quit.

## Settings

All settings live in `.env` and are checked when the app starts. If one is missing or wrong, the app stops and names it.

| Setting | Required | Default | What it does |
| --- | --- | --- | --- |
| `LLM_BASE_URL` | Yes | | The LLM server address (OpenAI-compatible) |
| `LLM_API_KEY` | Yes | | Your API key |
| `LLM_MODEL` | Yes | | The model name |
| `LLM_TIMEOUT_SECONDS` | No | 30 | How long to wait for the model |
| `LOG_LEVEL` | No | INFO | DEBUG, INFO, WARNING or ERROR |
| `GYM_NAME` | No | Pulse Fitness Center | The gym's name, used in the prompt |
| `GYM_INFO_PATH` | No | `data/gym_info.md` | The gym's information file |
| `PROMPT_TOKENS_WARNING` | No | 3000 | Log a warning when a question sends more tokens than this |

## Project structure

```
app/
├── core/          settings, logging and enums
├── prompts/       every text we send to the model
├── providers/     talks to outside services (the LLM)
├── services/      the gym's logic
├── api/           HTTP routes (Session 3)
├── repositories/  database access (Sessions 5-6)
└── main.py        creates every part and connects them
data/              the gym's information
docs/              the RFC and design decisions
```

Calls go one way: API → services → providers and repositories. The reasons are in [`docs/RFC.md`](docs/RFC.md) (decision AD-1).

## Troubleshooting

- **`No module named 'app'`:** run the command from the project folder, with `uv run python -m app.main`.
- **Configuration error on start:** the message names the missing or wrong setting. Check `.env` against `.env.example`.
- **"The assistant is not available right now":** the model server is busy or slow (the free tier gives 429 or 503 errors at times). Wait a minute, raise `LLM_TIMEOUT_SECONDS`, or try another `LLM_MODEL`. The details are in the log.
