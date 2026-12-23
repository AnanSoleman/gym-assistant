# Gym Booking Assistant

An AI assistant for a gym (Pulse Fitness Center, a fictional gym in Giza). It answers members' questions from the gym's own information, lets members book and cancel spots in group classes, and lets staff upload the gym's documents (PDF, Markdown, text) so they can be read and cut into searchable chunks. It works in Arabic and English.

Built step by step in the course *AI Engineering with Python* (Program 1).


## Requirements

- Python 3.14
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
uv run fastapi dev
```

Then open <http://127.0.0.1:8000/docs>. FastAPI writes this page from the code, and every endpoint can be tried from it.

The free Gemini tier is sometimes busy or limited. If `/chat` returns a 503, wait a minute or change `LLM_MODEL` in `.env`.

## API

| Method | Path | What it does |
| --- | --- | --- |
| GET | `/health` | Is the service alive? |
| POST | `/chat` | Ask a question about the gym |
| GET | `/classes?type=&day=` | List the classes, filtered by type or day |
| GET | `/classes/{class_id}` | One class |
| GET | `/classes/{class_id}/availability` | How many spots are left |
| POST | `/bookings` | Book a spot in a class |
| GET | `/bookings/{reference}` | Look up a booking |
| DELETE | `/bookings/{reference}` | Cancel a booking |
| POST | `/documents` | Upload a gym document (PDF, TXT or MD) |
| GET | `/documents` | List the uploaded documents |
| GET | `/documents/{document_id}/chunks` | The chunks one document was cut into |

- The member's phone number goes in the `X-Member-Phone` header for look-up and cancel, never in the URL (URLs end up in server logs).
- Every error has the same shape: `{"error": {"code", "message", "details"}}`. Error messages name the field that was wrong and never repeat the value.
- A booking that doesn't exist and a booking that belongs to someone else get the same 404, so references can't be guessed.
- The full contract, with every status code, is in [`docs/RFC.md`](docs/RFC.md), section 9.

### Errors you can expect

| Status | Code | When |
| --- | --- | --- |
| 404 | `not_found` | No such class, booking or document |
| 409 | `conflict` | The class is full, or you are already booked in it |
| 413 | `file_too_large` | The upload is over the size limit |
| 415 | `unsupported_file` | Not a PDF, TXT or MD file, or the content doesn't match its name |
| 422 | `validation_error` | A field is missing or invalid |
| 422 | `empty_document` | The file was accepted but no text could be read from it |
| 503 | `unavailable` | The language model is not answering |

## How uploads are kept safe

Every uploaded file is treated as dangerous until it passes every check:

1. **The name is cleaned.** Folders in the name (`../../gym_info.md`) are removed. The cleaned name is only shown back, and never used as a path.
2. **The type is on an allowlist:** PDF, TXT or MD only.
3. **The file is saved under a random name,** with the size limit enforced while it is written.
4. **The content must match the type.** A file named `.pdf` has to start like a PDF, and a text file must be real text.
5. **Limits:** a maximum size, a maximum number of PDF pages, and no password-protected PDFs.
6. **Rejected files are deleted.** Only accepted files stay in `data/uploads/`.
7. **The text is cleaned** (invisible characters, Arabic presentation forms and decorative stretching are normalized), then cut into chunks of about 800 characters with an overlap of 120, so a chunk never mixes two pages or sections. Each chunk remembers its page or section.
8. **Broken Arabic text is detected.** Some PDFs extract Arabic with split words. This can't be repaired, so the upload response carries a warning for the affected page.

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
| `CLASSES_PATH` | No | `data/classes.json` | The gym's class timetable |
| `PROMPT_TOKENS_WARNING` | No | 3000 | Log a warning when a question sends more tokens than this |
| `UPLOAD_DIR` | No | `data/uploads` | Where accepted uploads are stored |
| `MAX_UPLOAD_MB` | No | 5 | The largest file accepted (1 to 50) |
| `MAX_PDF_PAGES` | No | 50 | The most pages a PDF may have |
| `CHUNK_SIZE` | No | 800 | The size of each chunk, in characters |
| `CHUNK_OVERLAP` | No | 120 | How much of the previous chunk each chunk repeats (must be less than half of `CHUNK_SIZE`) |

## Try it

| Do this | You should see |
| --- | --- |
| `GET /classes` | 7 classes |
| `GET /classes?type=yoga` | The 2 Yoga classes |
| `POST /bookings` with class 5 and the example body | 201 and a reference like `PFC-3F9A1C` |
| The same `POST /bookings` again | 409 "already booked" |
| `GET /classes/5/availability` | 14 spots left |
| `DELETE /bookings/{reference}` with the `X-Member-Phone` header | 204, and the spot is free again |
| `POST /bookings` with `"phone": "abc"` | 422 that names `phone` and does not repeat the value |
| `POST /documents` with a file from `data/gym_docs/` | 201 with the number of chunks, and warnings if any |
| `POST /documents` with a file named `report.pdf` that is really text | 415 "named .pdf, but it is not a PDF" |
| `POST /documents` with a file name like `../gym_info.md` | 201 as `gym_info.md`, and the real `data/gym_info.md` is untouched |
| `POST /chat` with `LLM_BASE_URL` pointing to a wrong address | 503 `unavailable`, not a crash |

## Session 1: why a plain model is not enough

The four attempts on the gym question *"Is Coach Sara teaching Yoga on Thursday, and how much is the monthly membership?"*:

1. **No information:** the model did not know the gym and asked which gym was meant.
2. **One document:** a correct answer: Thursday 7:00 PM, 600 EGP.
3. **All the documents at once:** the same answer, with about 200 times more tokens, slower and more expensive.
4. **Asked to book:** the model said "done", but nothing was saved. This is the reason the assistant needs tools, which come in later sessions.

## Project structure

```
app/
├── core/          settings, logging, enums and errors
├── prompts/       every text we send to the model
├── providers/     talks to outside services (the LLM)
├── services/      the gym's logic
│   ├── answer.py        answers a question from the gym information
│   ├── booking.py       classes, free spots and bookings
│   ├── ingestion.py     runs every upload step in order
│   ├── file_checks.py   name, type and content checks
│   ├── loaders.py       reads PDF, Markdown and text into blocks
│   ├── cleaning.py      cleans extracted text
│   └── chunking.py      cuts text into overlapping chunks
├── repositories/  where the data is stored (in memory for now)
├── api/
│   ├── routes/    one file per feature
│   ├── schemas/   the shape of every request and response
│   ├── errors.py  turns errors into the one error shape
│   └── limits.py  the request size limit
└── main.py        creates the app and connects every part
data/
├── gym_info.md    the gym's information
├── classes.json   the class timetable
├── gym_docs/      sample documents for uploading (prices, guidelines, policies, coaches)
└── uploads/       accepted uploads (not committed)
docs/              the RFC and design decisions
```

Calls go one way: API → services → providers and repositories. Services never import FastAPI, and only providers call outside services. The reasons are in [`docs/RFC.md`](docs/RFC.md) (decision AD-1).

## Troubleshooting

- **`No module named 'app'`:** run the command from the project folder, the one with `pyproject.toml`.
- **Configuration error on start:** the message names the missing or wrong setting. Check `.env` against `.env.example`.
- **503 from `/chat`:** the model server is busy or slow (the free tier gives 429 or 503 errors at times). Wait a minute, raise `LLM_TIMEOUT_SECONDS`, or try another `LLM_MODEL`. The details are in the log.
- **A rejected upload:** the response names the reason (type, content, size or empty text). Rejected files are never kept.
