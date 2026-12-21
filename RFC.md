# RFC-001: Gym Booking Assistant

| RFC | Status | Authors |
| --- | --- | --- |
| RFC-001: Gym Booking Assistant (Pulse Fitness Center) | Accepted (Session 2) | Anan Hossam |

---

## 1. Problem

| Question | Answer |
| --- | --- |
| What hurts today? | Reception answers the same questions all day (prices, class times, rules). Classes and personal training can only be booked at the desk or by phone, during opening hours. Different staff give different answers about prices and cancellation. |
| What do we want instead? | An assistant that answers from the gym's own documents and books classes and personal training sessions in the real timetable, in Arabic or English, at any time. |
| How, in one line? | An agentic RAG system: the model picks a tool (search the documents, list classes, check free spots, book, cancel) and answers only from what the tools return. |
| What must it never do? | Give medical advice, diet or supplement plans, or diagnose an injury. |

---

## 2. Goals and Non-goals

**Goals**

| ID | Goal |
| --- | --- |
| G-1 | Fewer repeated questions for reception, at the desk and on the phone |
| G-2 | Members can book classes and personal training outside opening hours |
| G-3 | The same correct answer every time, with its source |

**Non-goals**

| Non-goal | Why not | What the assistant does instead |
| --- | --- | --- |
| Medical advice, injury diagnosis, diet or supplement plans | Dangerous and a legal risk | Suggests seeing a doctor, or booking a session with a certified coach |
| Personalized workout plans | Needs a qualified coach who knows the member | Suggests booking a personal training session |
| Emergencies (injury, fainting, chest pain) | A chat is the wrong channel when every minute counts | Points to emergency services and to the staff in the building |
| Payments and selling memberships | Not possible to do safely in ten sessions | Nothing: payments and sign-ups stay at reception |
| Health records and body measurements | A privacy risk, and not needed to book | Stores only the member's name and phone |

---

## 3. Requirements

| ID | Requirement | Comes from |
| --- | --- | --- |
| FR-1 | Answer gym questions from the relevant parts of the gym's documents, and show the source | Session 1, Attempts 1 and 3: the model did not know the gym; sending everything was slow and expensive |
| FR-2 | List classes by type, coach and day, with the free spots left | Question: "Is Coach Sara teaching Yoga on Thursday?" |
| FR-3 | Book a class or a personal training session in a free spot, after the member confirms | Session 1, Attempt 4: the model said "booked" and nothing was saved |
| FR-4 | Look up, cancel or reschedule an existing booking | Question: "I can't make it, can I change my time?" |
| FR-5 | Ask a clarifying question when details are missing (which class, day, name, phone) | Question: "I want to do yoga" (which day? which time?) |
| FR-6 | Refuse medical and diet advice, and point to a doctor or a coach | Non-goals |
| FR-7 | Let staff upload and update the gym's documents | Prices and the timetable change; Attempt 2 worked only because we picked the file by hand |
| FR-8 | Work in Arabic and English | Members write in both |

---

## 4. Core Flow

What happens to one member message:

1. The member writes a message, in Arabic or English.
2. The agent reads it, with the conversation so far, and picks a tool, or asks a clarifying question.
3. **Read tools** run on their own: they search the documents or the timetable and return what they found.
4. Before any **write tool** (book, cancel, reschedule), the agent shows the details and waits for the member's "yes".
5. The agent answers only from what the tools returned, with the source, or says it doesn't know.

**The agent's tools**

| Tool | Read or write | Serves |
| --- | --- | --- |
| `search_gym_docs` | Read | FR-1 |
| `list_classes` | Read | FR-2 |
| `check_availability` | Read | FR-2, FR-3 |
| `book_session` | Write | FR-3 |
| `get_booking` | Read | FR-4 |
| `cancel_or_reschedule` | Write | FR-4 |

FR-5, FR-6 and FR-8 are how the agent behaves, not tools. FR-7 is for staff, so it becomes an API endpoint (Session 4), not an agent tool.

---

## 5. Key Constraints

| ID | Constraint | Protects |
| --- | --- | --- |
| C-1 | **Grounding:** every factual answer comes from a document or a tool result; otherwise "I don't know" | Members (Session 1, Attempt 1) |
| C-2 | **Safety:** never gives a diagnosis, diet plan, supplement advice or treatment advice | Members, coaches, the gym manager |
| C-3 | **Confirm before writing:** read tools run freely; book, cancel and reschedule only after the member says yes | Members, receptionists (Session 1, Attempt 4) |
| C-4 | **Privacy:** member data is limited to name and phone, and is never written to logs in plain text | Members |
| C-5 | **Resilience:** if the LLM is down or slow, the member gets a clear message and no booking is left half-written | Receptionists, the gym manager |
| C-6 | **Changeability:** switching the LLM or embedding model is a configuration change only | Us, the developers |
| C-7 | **Cost and speed:** send only the text that answers the question; a typical answer in under 10 seconds (to be measured) | The gym manager, members (Session 1, Attempt 3) |
| C-8 | **Capacity and rules:** a class never goes above its maximum (15), and booking and cancellation rules from the gym's document are always applied | Members, coaches |

---

## 6. Structure: the Layers

```mermaid
flowchart LR
    UI[Chat UI<br/>Session 10] --> API[API<br/>Session 3]
    API --> S[Services<br/>logic + agent]
    S --> P[Providers<br/>LLM, embeddings]
    S --> R[Repositories<br/>only DB access]
    R --> DB[(PostgreSQL<br/>+ pgvector)]
    P --> LLM[LLM server]
```

| Layer | Its one job | May call | Arrives in |
| --- | --- | --- | --- |
| Core | Settings, logging and enums | Nothing (every layer uses it) | Session 2 |
| Prompts | Every text we send to the model | Nothing | Session 2 |
| Providers | Talk to outside services: the LLM, later the embedding model | Outside services | Session 2 |
| Services | The gym's logic; later the agent and its tools | Providers, repositories | Session 2 |
| Entry point (`main.py`) | Create every part and connect them | Everything | Session 2 |
| API | Receive HTTP requests, check them with schemas, return responses | Services | Session 3 |
| Repositories | Every read and write to the database | The database | Sessions 5-6 |

**Rules between the layers**

- Calls go one way: API → services → providers and repositories. Never back.
- Services never import FastAPI. The API never runs SQL or calls the LLM.
- Only repositories talk to the database. Only providers call outside services.
- Settings are read only through `core/config.py`.
- Logging goes through the central logger, never `print()`.

---

## 7. Decisions (ADRs)

| ADR | Decision | Status | Session |
| --- | --- | --- | --- |
| AD-1 | Code structure | Accepted | Session 2 |
| AD-2 | Database | | Session 5 |
| AD-3 | Making bookings safe | | Session 6 |
| AD-4 | Search: by meaning, by words, or both | | Session 7 |
| AD-5 | LLM provider and answer format | | Session 8 |
| AD-6 | Agent loop: by hand or a framework | | Session 9 |

### AD-1: Code structure

- **Status:** Accepted (Session 2)
- **Context:** Session 1's `ask.py` does everything in one file, and the smell hunt found nine smells in it. The next sessions add an API, a database, search and booking. If they all go into the same file, every change risks breaking the others.
- **Options considered:** keep one file; split into layers (core, prompts, providers, services, repositories, API); use a big framework that decides the structure for us.
- **Decision:** layers, with calls going one way only (section 6).
- **Consequences:** each smell gets one clear owner; services can be tested with a fake LLM; switching the LLM touches one file (C-6). The cost: more files and setup before the first feature, and everyone has to learn where things go.

---

## 8. Risks and Open Questions

| ID | Risk or question | Plan |
| --- | --- | --- |
| R-1 | The agent books the wrong class or time after misunderstanding the member | Always show the details and confirm before booking (C-3) |
| R-2 | Free or small models are weak in Arabic | Test Arabic early, before building on it |
| R-3 | The free Gemini tier returned 429 (too many requests) and 503 (service unavailable) errors, and requests timed out during Session 2 | A configurable timeout, one clear `LLMError` and a log line (C-5); switch to a lighter model in `.env`; Ollama as a fallback |
| Q-1 | How does a member prove a booking is theirs before cancelling? | Booking reference and phone number (to be decided in Session 6) |
| Q-2 | What happens when a class is full: a waiting list, or just "full"? | Just "full" for now; a waiting list is out of scope |

---

## 9. API Contract (Session 3)

To be written in Session 3: a table with every endpoint, its method, and every status code it can return.

---

## Glossary

| Term | Meaning |
| --- | --- |
| RFC | Request for Comments: a short design written before building, shared so others can comment while changes are cheap |
| ADR | Architecture Decision Record: a short note for one important choice, its options and its cost |
| Agent | A model that decides which tool to use next, in a loop, until it can answer |
| Tool | A function the agent may call, such as searching documents or booking a spot |
| Read tool / write tool | A read tool only looks; a write tool changes the timetable and needs the member's confirmation |
| RAG | Retrieve the relevant text first, then generate the answer from it |
| Grounding | Answering only from retrieved text or tool results |
