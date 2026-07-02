# Aethera | Intelligent AI Support Chatbot

An intelligent support and FAQ chatbot designed with Natural Language Processing (NLP) technologies, featuring contextual response generation and automatic interaction logging.

## Core Technologies
- **Python Backend**: NLTK (Tokenization, Lemmatization, Jaccard Similarity), Hugging Face Transformers (DistilBERT Question Answering), Flask.
- **Database**: SQLite3 (Interactions and logs storage).
- **Frontend**: Clean Vanilla HTML5, CSS3 (Premium glassmorphic dark theme, responsive layout, custom animations), Vanilla JavaScript.

---

## File Structure
```text
E:\chatbot\
│
├── static/
│   ├── script.js          # Handles typing effects, messages, UI interactivity
│   └── style.css           # Premium styling, glassmorphism, responsive grid
│
├── app.py                  # Flask web server and routing API
├── chatbot.py              # NLP engine (NLTK matching & Transformers pipeline)
├── database.py             # SQLite interaction logger and database setup
├── index.html              # Chat dashboard and welcome panel markup
├── knowledge_base.py       # Local FAQ dictionary content
├── requirements.txt        # Backend dependencies
└── .gitignore              # Repository safety rule list
```

---

## Installation & Setup

1. **Install Dependencies**:
   Ensure you have Python 3 installed. Run the following command to install the required libraries:
   ```bash
   pip install -r requirements.txt
   ```

2. **Initialize the Database**:
   Create the SQLite database (`chatbot.db`) and structure the logs table:
   ```bash
   python database.py
   ```

3. **Run the Application**:
   Start the Flask development server:
   ```bash
   python app.py
   ```
   Open your browser and navigate to: **`http://127.0.0.1:5000`**

---

## Architecture & Features

### 1. NLTK FAQ Matcher
When you query the bot, it doesn't just do an exact string match. It uses NLTK's `word_tokenize` and `WordNetLemmatizer` to clean and normalize your query (e.g. converting plurals to singular, stripping punctuation). It then calculates the **Jaccard Similarity** (intersection over union) against the FAQ keys. If a match exceeds the threshold, it responds immediately.

### 2. Transformers Wikipedia QA Extraction
If the query is not in the FAQs, the bot searches Wikipedia. If a page exists, rather than just dumping the raw text, it loads a **Hugging Face Question Answering Pipeline** (`distilbert-base-cased-distilled-squad`). It uses the retrieved Wikipedia summary as context to extract the specific answer to your query. If the extraction score is too low, it gracefully falls back to the top summary sentences.

### 3. SQLite Logs
All user interactions, bot responses, exact source engines ("FAQ Match (NLTK)", "Wikipedia AI (Transformers)", etc.), and timestamps are logged to `chatbot.db` inside the `interaction_logs` table for training and monitoring.
