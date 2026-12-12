# AI Exam Preparation Assistant

A Streamlit app that helps university students revise from their own PDFs: question answering with page references, notes, MCQs, scored quizzes, important questions, voice and chat history.

## 1. Architecture

```
PDF ─► PyMuPDF (text per page) ─► LangChain splitter (chunks)
    ─► Gemini embeddings ─► SQLite (chunks + vectors)

Question ─► embedding ─► FAISS search over the selected documents
         ─► top 6 chunks + prompt ─► Gemini ─► answer with page references
```

- **RAG:** the model is given only the retrieved passages and told to say when the answer is not there.
- **Generators** (notes, MCQs, quiz, important questions) read whole pages, or the best matching chunks when you type a topic.
- **FAISS** is an in-memory index built from the vectors stored in SQLite, so the two never get out of step.
- **LangChain** is used for text splitting and the question-answering prompt template.
- **Embeddings** come from the Gemini API, which avoids a large local model download.

## 2. Folder structure

```
ai-exam-assistant/
├── app.py                  entry point and navigation
├── requirements.txt
├── .env.example            copy to .env and add your key
├── .streamlit/config.toml  light and dark themes (purple and pink), upload limit (50 MB)
├── core/                   logic, no interface code except secrets lookup
│   ├── config.py           settings
│   ├── database.py         SQLite
│   ├── llm.py              Gemini calls, retries, fallback model
│   ├── pdf_processor.py    text extraction and chunking
│   ├── vector_store.py     FAISS search
│   ├── rag.py              indexing and question answering
│   ├── generators.py       notes, MCQs, quiz, important questions
│   └── voice.py            text-to-speech
├── views/                  one file per screen
└── tests/                  automated tests (no API key needed)
```

## 3. Setup in VS Code

**You need:** Python 3.12 or 3.13, VS Code with the Python extension, and a Gemini API key from https://aistudio.google.com/apikey.

1. Unzip the project and choose **File → Open Folder** on `ai-exam-assistant`.
2. Open a terminal (**Terminal → New Terminal**).
3. Create and activate a virtual environment.

   Windows (PowerShell):
   ```powershell
   py -3.12 -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
   If activation is blocked, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once.

   macOS / Linux:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
4. Install the packages:
   ```bash
   pip install -r requirements.txt
   ```
5. Press `Ctrl+Shift+P`, choose **Python: Select Interpreter**, and pick `.venv`.
6. Copy `.env.example` to `.env` and put your key after `GEMINI_API_KEY=`. Never commit or share `.env`.
7. Run:
   ```bash
   streamlit run app.py
   ```
   The app opens at http://localhost:8501. Stop it with `Ctrl+C`.

## 4. Settings

| Variable | Default | Purpose |
|---|---|---|
| `GEMINI_API_KEY` | (required) | Your API key |
| `GEMINI_MODEL` | `gemini-3.8-flash` | Main model |
| `GEMINI_FALLBACK_MODEL` | `gemini-3.5-flash-lite` | Used if the main model is busy or unavailable |
| `GEMINI_EMBEDDING_MODEL` | `gemini-embedding-2` | Embeddings. After changing it, upload your PDFs again |
| `APP_PASSWORD` | empty | Password screen, for deployed copies |
| `APP_NAME` | `ExamPrep AI` | Name shown next to the logo |
| `UNIVERSITY_NAME` | empty | Your university, shown above the dashboard title |

Google changes model names and free-tier limits from time to time. Check https://ai.google.dev/gemini-api/docs/models if a model stops working.

**Appearance.** Colours are set in `.streamlit/config.toml` (`[theme.light]` and `[theme.dark]`). Viewers can switch themes from the menu at the top right (Settings); by default the app follows the computer's light or dark setting.

## 5. Testing

### Automated
```bash
pytest -q
```
These use a fake AI, so they check the app's logic and screens, **not** the quality of Gemini's answers or your key.

### Manual (with your real key)
Use a short lecture PDF of 5–15 pages with selectable text.

| Feature | Do this | Expected |
|---|---|---|
| Upload | Upload two PDFs, then one of them again | Both are indexed; the repeat is reported as already in your library |
| Question answering | Ask something written on a known page | Correct answer citing that page |
| Not found | Ask something unrelated, e.g. cricket scores | "I could not find this in your uploaded material." |
| Follow-up | Ask "explain that more simply" | It stays on the same subject |
| Notes | Try each note type, then a page range | Notes cover only that range; download works |
| MCQs | Generate at Easy and Hard | Four options, hidden answer and explanation |
| Quiz | Answer some correctly and leave one blank | Score matches; blank gets 0 |
| Important questions | Generate | Four tabs and a download |
| Voice | Record a question | Text appears, an answer follows and is read aloud |
| History | Open, export, delete, clear all | Each action does what it says |

Always check a few answers and MCQ keys against the PDF. AI can be wrong even with page references.

## 6. Troubleshooting

| Problem | Fix |
|---|---|
| `streamlit` is not recognised | Activate `.venv`, or run `python -m streamlit run app.py` |
| No API key found | The file must be named `.env` (not `.env.txt`), next to `app.py`; restart the app |
| Rate limit or quota reached | Wait a minute; upload smaller PDFs; ask for fewer questions |
| Model is not available | Set `GEMINI_MODEL` in `.env` to a current model |
| No text found | The PDF is scanned images. Run OCR first (e.g. `ocrmypdf in.pdf out.pdf`) |
| Microphone not working | Allow it in the browser; use `localhost` or an `https` address |
| No spoken audio | Text-to-speech (gTTS) needs internet access; press play if autoplay is blocked |
| Start completely fresh | Stop the app and delete the `data` folder |

## 7. Deployment (Streamlit Community Cloud)

1. Push the folder to a GitHub repository. `.gitignore` already excludes `.env` and your data.
2. At https://share.streamlit.io create an app from the repository, with `app.py` as the main file.
3. In **Advanced settings**, choose Python 3.12 and add these secrets:
   ```toml
   GEMINI_API_KEY = "your key"
   APP_PASSWORD = "a strong password"
   ```
4. Deploy, then repeat the manual tests.

**Know before deploying**
- The app is **single-user**. Everyone who opens a deployed copy shares the same documents and chat history, and uses your API quota. Set `APP_PASSWORD`. Real multi-student use needs user accounts and per-user data.
- Cloud storage is temporary: uploads and history can disappear when the app restarts.

## 8. Privacy and limits

- Text from your PDFs, your questions and voice recordings are sent to Google's Gemini API. Spoken answers are sent to Google's text-to-speech service. Don't upload confidential material, and check Google's terms for how free-tier data is used.
- Images, diagrams and handwriting inside PDFs are not read. Tables and equations may extract imperfectly.
- Very large selections are shortened for notes and quizzes; the app warns on the notes page. Use a page range or topic for full coverage.

## 9. Possible extensions

User accounts, OCR for scanned PDFs, OpenAI as a second provider (change `core/llm.py` only), flashcards, and progress charts.
