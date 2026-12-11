# AI Chatbot using Python and NLTK

A desktop chatbot called **NLTK Buddy**. It reads a message, cleans it with NLTK, finds the closest intent in a JSON dataset and replies in a natural way. The window is built with Tkinter and uses a dark theme.

Everything runs locally. There are no API keys, no paid services and no cloud AI.

## Features

- NLTK text pipeline: tokenization, stopword handling and lemmatization
- Intent recognition by word overlap between the user message and the stored patterns
- Small spelling correction using NLTK edit distance (for example "machin learning" still works)
- 72 intents with about 690 patterns across greetings, general chat, FAQs, Python, AI, technology, education, motivation and farewell
- Replies rotate without repeating back to back, so the bot does not feel robotic
- Remembers your name during a chat, and answers time and date questions
- Fallback replies for questions it does not know
- Dark Tkinter window with online indicator, typing status, message bubbles, timestamps, scrollable history, Enter-key sending and a Clear chat button

## Project Structure

```
AI_Chatbot_NLTK/
├── chatbot.py
├── intents.json
├── requirements.txt
└── README.md
```

| File | Purpose |
|------|---------|
| chatbot.py | NLTK chat engine and Tkinter window |
| intents.json | Intents dataset: tags, patterns, responses and fallback replies |
| requirements.txt | Python package list |
| README.md | Project documentation |

## Installation (Windows + VS Code)

1. Install Python 3.9 or newer from python.org. Tick **Add Python to PATH** during setup. Tkinter comes with the Windows installer.
2. Open the `AI_Chatbot_NLTK` folder in VS Code (File > Open Folder).
3. Open a terminal in VS Code (Terminal > New Terminal) and create a virtual environment:

```
python -m venv venv
venv\Scripts\activate
```

4. Install the requirement:

```
pip install -r requirements.txt
```

5. Download the NLTK data. The program does this automatically on first run, but you can also do it yourself:

```
python -m nltk.downloader punkt punkt_tab stopwords wordnet omw-1.4
```

6. Run the chatbot:

```
python chatbot.py
```

The first run needs internet only to download the NLTK data. After that it works fully offline.

## Troubleshooting

- `python` not recognised: reinstall Python with Add to PATH ticked, or try `py chatbot.py`.
- `No module named tkinter`: reinstall Python and keep **tcl/tk and IDLE** selected. On Linux run `sudo apt install python3-tk`.
- Startup error about NLTK data: run the downloader command from step 5.
- Activation blocked in PowerShell: run `Set-ExecutionPolicy -Scope Process Bypass` and activate again.

## How It Works

```
User message
   -> expand short forms (what's -> what is)
   -> lowercase and remove punctuation
   -> word_tokenize
   -> lemmatize each word
   -> remove stopwords (question words are kept)
   -> fix small spelling mistakes
   -> compare with every pattern in intents.json
   -> best score above the threshold = intent
   -> pick a reply that was not used just before
   -> show it in the chat window
```

Steps in detail:

1. **Normalization.** The text is lowercased, short forms like "what's" are expanded and punctuation is removed.
2. **Tokenization.** `nltk.tokenize.word_tokenize` splits the sentence into words.
3. **Lemmatization.** `WordNetLemmatizer` brings words to their base form, so "learning", "learned" and "learns" all match "learn".
4. **Stopword handling.** Words from the NLTK English stopword list are removed. Question words such as what, how and who are kept because they change the meaning of a question.
5. **Spelling fix.** If a word is not in the known vocabulary, `nltk.metrics.distance.edit_distance` looks for a known word that is one edit away.
6. **Intent matching.** Every pattern in the dataset is cleaned in the same way when the bot starts. A user message is scored against each pattern with a Dice overlap score. A pattern fully contained in the message gets a minimum score, so long natural sentences still match. Matches that share only weak words such as "what" or "you" are ignored.
7. **Response selection.** Each intent keeps a shuffled list of replies and uses them one by one, so the same reply does not appear twice in a row.
8. **Fallback.** If no intent scores above the threshold, one of the fallback replies is used.

## intents.json Format

```json
{
  "bot_name": "NLTK Buddy",
  "intents": [
    {
      "tag": "python_intro",
      "category": "python",
      "patterns": ["what is python", "tell me about python"],
      "responses": ["Python is a high-level, beginner-friendly language..."]
    }
  ],
  "fallback_responses": ["Hmm, I'm not sure I understood that..."]
}
```

To teach the bot something new, add an intent with a unique `tag`, a few `patterns` and two or three `responses`, then restart the program. The placeholders `{time}`, `{date}` and `{name}` can be used inside responses.

## Dataset Summary

| Category | Intents |
|----------|---------|
| Greetings | 1 |
| General conversation | 14 |
| FAQs about the bot | 8 |
| Python | 15 |
| AI and NLP | 13 |
| Technology | 8 |
| Education and careers | 7 |
| Motivation | 5 |
| Farewell | 1 |
| **Total** | **72** |

## Sample Conversations

```
You : hi
Bot : Hey! Good to have you here. How can I help today?

You : my name is Riya
Bot : Hello Riya, I'll remember that for this chat.

You : what is python
Bot : Python is a high-level, beginner-friendly programming language known for readable code. It's used for web development, data analysis, automation, AI and much more.

You : difference between list and tuple
Bot : Lists let you add, remove and edit items. Tuples can't be modified after creation, which makes them a bit faster and safer for constant data.

You : i feel stressed
Bot : I'm sorry you're feeling this way. Take a slow breath, a short walk or a glass of water can help a little.

You : motivate me
Bot : You don't need to be perfect, you just need to be consistent.

You : what is the capital of france
Bot : Hmm, I'm not sure I understood that. Could you rephrase it? You can ask me about Python, AI, tech, studies or motivation.

You : what is my name
Bot : You're Riya. I remember it from earlier.

You : bye
Bot : See you later! Come back anytime you want to chat.
```

Replies are picked from several options, so your wording may differ from these samples.

## Technologies Used

- Python 3
- NLTK: word_tokenize, stopwords, WordNetLemmatizer, edit_distance
- Tkinter and ttk for the GUI
- JSON for the dataset
- Standard library modules: json, re, random, os, datetime

## Limitations and Future Improvements

- Matching is based on word overlap, so it does not understand meaning the way a trained model does.
- English only.
- Conversation memory is limited to the user's name.
- Possible next steps: TF-IDF with cosine similarity, a scikit-learn classifier trained on the patterns, more intents, saving the chat history to a file, and unit tests.

## System Architecture & Execution Flow

![AI Chatbot System Architecture](image/089425ae-6d24-4150-95b5-eab5e0d08392.webp)

### Functional Block Diagram
![AI Chatbot Functional Block Diagram](image/69a32710-2b42-4131-b8d9-133e481a8c08.webp)
