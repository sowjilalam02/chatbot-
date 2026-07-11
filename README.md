python # AI Chatbot Web App

A full-stack chatbot: a plain **HTML / CSS / JavaScript** frontend (no
frameworks, no build step) talking to a **Node.js + Express** backend, which
proxies conversations to any OpenAI-compatible AI provider (Groq,
OpenRouter, OpenAI, etc.) and streams the reply back token-by-token.

![tech](https://img.shields.io/badge/frontend-HTML%2FCSS%2FJS-orange)
![tech](https://img.shields.io/badge/backend-Node.js%20%2B%20Express-green)
![tech](https://img.shields.io/badge/storage-JSON%20file-blue)

---

## Features

- 💬 Real-time chat UI with streaming AI responses (tokens appear as they're generated)
- 🗂️ Multiple conversations — create, switch between, and delete them
- 🧠 Context is retained within each conversation (full history is sent to the AI on every turn)
- 🔎 Client-side search across your past conversation titles
- 🎭 Persona/system-prompt picker (General, Coding Mentor, Creative Writer, Interview Coach, Tutor)
- 🛟 Graceful error handling (network failures, missing API key, provider errors) surfaced in the UI
- 💾 Simple JSON-file storage — zero external database setup required

---

## Project Structure

```
chatbot-app/
├── backend/
│   ├── server.js        # Express app: REST API + streaming endpoint + static hosting
│   ├── db.js             # JSON-file storage layer (conversations & messages)
│   ├── aiService.js       # Calls the AI provider's OpenAI-compatible /chat/completions API
│   ├── personas.js        # System-prompt presets for the persona selector
│   ├── .env.example       # Copy to .env and fill in your API key
│   ├── package.json
│   └── data/               # conversations.json is created here at runtime
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js          # All frontend logic — vanilla JS, no frameworks
└── README.md
```

---

## 1. Prerequisites

- [Node.js](https://nodejs.org/) v18 or later (native `fetch` support is required)
- A free API key from **one** OpenAI-compatible provider, for example:
  - [Groq](https://console.groq.com/keys) — fast inference, generous free tier (recommended)
  - [OpenRouter](https://openrouter.ai/keys) — offers several free models (`...:free` suffix)
  - [OpenAI](https://platform.openai.com/api-keys)

## 2. Setup

```bash
# 1. Enter the backend folder
cd backend

# 2. Install dependencies
npm install

# 3. Configure your API key
cp .env.example .env
```

Open `backend/.env` and fill in your provider details. It's pre-filled with
a Groq example — just paste your key:

```env
PORT=3000
API_BASE_URL=https://api.groq.com/openai/v1
API_KEY=your_groq_api_key_here
MODEL=llama-3.1-8b-instant
```

To use a different provider, swap in one of the other presets already
written (commented out) in `.env.example` — for example OpenRouter:

```env
API_BASE_URL=https://openrouter.ai/api/v1
API_KEY=your_openrouter_api_key_here
MODEL=meta-llama/llama-3.1-8b-instruct:free
```

Any provider that implements the standard `/chat/completions` endpoint
(request/response shape identical to OpenAI's) will work — just change the
three variables above.

## 3. Run it

```bash
# from the backend/ folder
npm start
```

Then open **http://localhost:3000** in your browser. The Express server
serves the frontend directly, so there's nothing else to start.

(For auto-restart on file changes during development: `npm run dev`.)

## 4. Usage

1. Click **+ New Chat** in the sidebar. Optionally pick a persona first from
   the dropdown in the top-right — it's locked in once the conversation starts.
2. Type a message and press **Enter** (Shift+Enter for a new line) or click **Send**.
3. Watch the AI's reply stream in live.
4. Click any conversation in the sidebar to reopen it — full history is preserved.
5. Use the search box to filter conversations by title.
6. Click **Delete** to permanently remove the open conversation.

---

## How It Works

1. The browser sends `POST /api/conversations/:id/messages` with the new
   user text.
2. The backend appends that message to the conversation's JSON record,
   rebuilds the **full message history** (system prompt + every prior
   turn), and forwards it to the AI provider with `stream: true`.
3. The provider streams back Server-Sent-Event chunks; the backend parses
   each chunk and immediately re-writes the token to the HTTP response
   (chunked transfer encoding) — no buffering.
4. The frontend reads the response body with `ReadableStream` / `fetch`
   and appends each chunk to the DOM as it arrives, giving a live "typing"
   effect with **no external streaming library**.
5. Once the stream ends, the full assistant reply is saved back to storage
   so it's available next time the conversation is opened.

## Technical Decisions

- **JSON file storage instead of SQLite/Mongo:** the assignment explicitly
  allows a flat file, and it keeps the project runnable with zero external
  services or native build steps (`better-sqlite3`, for instance, requires
  a native compile step that can fail in constrained environments). All
  storage logic is isolated in `db.js` behind a small function-based API
  (`listConversations`, `getConversation`, `addMessage`, …), so swapping in
  a real database later only means rewriting that one file.
- **Streaming via raw chunked HTTP instead of `EventSource`:** `EventSource`
  only supports `GET` requests, but sending a message is naturally a `POST`.
  Instead, the backend keeps the connection open and `res.write()`s each
  token as it's decoded from the provider's SSE stream; the frontend reads
  the same stream with `response.body.getReader()`. This avoids pulling in
  any extra library on either side.
- **Provider-agnostic AI client:** `aiService.js` only assumes an
  OpenAI-compatible `/chat/completions` shape, so switching between Groq,
  OpenRouter, or OpenAI is a three-line `.env` change with no code edits.
- **Auto-titling:** a conversation's title is derived from the first user
  message rather than requiring a separate "name your chat" step, keeping
  the UI friction-free.

## Error Handling

- Missing/invalid API key or provider errors are caught server-side and
  streamed into the chat as an inline `[Error: ...]` note, plus surfaced as
  a dismissible banner in the UI — the app never silently fails.
- Network failures on the frontend (fetch rejection, non-2xx status) show
  the same error banner without losing the conversation state.
- The user's message is always persisted **before** the AI call is made, so
  a failed AI request never loses what the user typed.

## Known Limitations / Future Improvements

- Storage is a single JSON file — fine for a demo/single-user app, but a
  real deployment with concurrent users should move to SQLite or MongoDB
  (the `db.js` interface is designed to make that swap isolated).
- No authentication — anyone with access to the deployed URL can see all
  conversations. Adding user accounts would be the natural next step.
