# Project Notes: AI Chatbot using Python and NLTK

## Resume Summary

**AI Chatbot using Python and NLTK** | Python Development Intern

- Built a desktop chatbot in Python that understands English questions and replies using an intent dataset of 72 intents and about 690 patterns stored in JSON.
- Created an NLP pipeline with NLTK covering tokenization, lemmatization, stopword handling and edit-distance spelling correction to normalise user input.
- Implemented intent recognition using word-overlap scoring with a confidence threshold, plus fallback replies for unknown questions.
- Added non-repeating response selection, session memory for the user's name, and live time and date answers to make conversations feel natural.
- Designed a dark-theme Tkinter interface with message bubbles, timestamps, online and typing status, scrollable history, Enter-key sending and a clear-chat option.
- Tested the matching logic on every dataset pattern, on rephrased questions and on unrelated questions to confirm fallback behaviour.

**Short version (one line):** Developed an NLTK-based chatbot with a Tkinter GUI and JSON intent dataset that preprocesses text, detects user intent and responds locally without any external API.

## Viva / Interview Questions and Answers

**1. What does your project do?**
It is a desktop chatbot. The user types a message, the program cleans it with NLTK, finds the closest matching intent in intents.json and shows a reply in a Tkinter window.

**2. Why did you use NLTK?**
NLTK gives ready tools for text processing: a tokenizer, a stopword list, a lemmatizer and edit distance. It is lightweight, free, runs offline and is good for learning NLP.

**3. What is tokenization?**
Splitting a sentence into smaller units called tokens, usually words. I use `word_tokenize`. For example "what is python" becomes `['what', 'is', 'python']`.

**4. What is the difference between stemming and lemmatization? Which one did you use?**
Stemming cuts word endings and can create non-words, for example "studies" to "studi". Lemmatization uses a dictionary and gives a real word, for example "studies" to "study". I used the WordNet lemmatizer because the results are cleaner.

**5. What are stopwords and why remove them?**
Common words like "the", "is" and "a" that add little meaning. Removing them lets the important words decide the match. I keep question words like what, how and who because they matter in questions.

**6. Why did you keep some words from the stopword list?**
Without "what" and "how", sentences such as "what is python" and "how is python" would reduce to the same thing. Keeping them preserves intent. I also treat them as weak words, so a match based only on "what" or "you" is not accepted.

**7. How does intent recognition work?**
When the bot starts, every pattern in the JSON file is preprocessed into a set of words. For a user message I preprocess it the same way and compare it with each pattern set. The score is `2 * common_words / (words_in_message + words_in_pattern)`. The intent with the best score is chosen if it is at least 0.55.

**8. Why a threshold of 0.55?**
It was chosen by testing. Lower values caused wrong matches for unrelated questions, and higher values missed longer natural sentences. Below the threshold the bot uses a fallback reply.

**9. How do you handle long sentences like "can you tell me what python is used for"?**
If all words of a pattern (with at least two words) appear in the message, the score is raised to at least 0.75. This lets extra words in the sentence be ignored.

**10. What happens when the bot does not understand?**
No intent reaches the threshold, so a random fallback response is shown and it suggests topics the user can ask about.

**11. How did you make the answers less repetitive?**
Each intent has several responses. I shuffle them and use them one by one, and I make sure the first reply of a new shuffle is not the same as the last reply shown.

**12. How does spelling correction work?**
For words not in the known vocabulary (and at least five letters long), I check known words of similar length and use NLTK `edit_distance`. If a word is only one edit away it is replaced, so "pythn" becomes "python".

**13. Why JSON for the dataset?**
JSON is simple, readable and easy to edit without touching the code. Python loads it directly into lists and dictionaries with the `json` module.

**14. How would you add a new topic?**
Add a new object in intents.json with a unique tag, some patterns and a few responses, then restart the app. No code change is needed.

**15. How does the bot remember the user's name?**
A regular expression looks for phrases like "my name is" or "call me". The name is stored in `self.user_name` and inserted into replies where `{name}` appears. It is cleared when the chat is cleared.

**16. How is the Tkinter chat window built?**
The header, input bar and chat area are Frames. The chat area is a Canvas with a Frame inside it, and each message is a Label with wrapped text, so it can scroll. A scrollbar and mouse wheel control the canvas.

**17. How does the Enter key send the message?**
`self.entry.bind("<Return>", self.send_message)` calls the same function as the Send button.

**18. Why use `root.after` for the bot reply?**
It waits 700 ms and shows a "typing..." status, which feels more natural, and it does not freeze the window the way `time.sleep` would.

**19. What are the limitations?**
It matches words, not meaning, so unusual phrasing can fail. It supports only English and has very limited memory. It cannot answer questions outside the dataset.

**20. How could you improve it?**
Use TF-IDF with cosine similarity or a scikit-learn classifier, add more training patterns, keep chat history in a file, add unit tests, and support more languages.

**21. How is this different from ChatGPT?**
ChatGPT is a large language model trained on huge data that generates new text. My chatbot is a retrieval-based system. It chooses from replies written in advance, so it is predictable and runs locally and quickly.

**22. How did you test it?**
I checked that every pattern in the dataset maps to its own intent, tried rephrased and misspelled questions, tried unrelated questions to confirm the fallback, and checked that duplicate patterns across intents did not collide.
