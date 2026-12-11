import json
import os
import random
import re
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk

import nltk
from nltk.corpus import stopwords
from nltk.metrics.distance import edit_distance
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize

INTENTS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "intents.json")

COLORS = {
    "window": "#0f1117",
    "header": "#171a24",
    "chat": "#0f1117",
    "input_bar": "#171a24",
    "entry": "#232838",
    "user_bubble": "#3b6cf6",
    "bot_bubble": "#222737",
    "text": "#e9edf6",
    "muted": "#8b94a9",
    "accent": "#3b6cf6",
    "accent_hover": "#5a85ff",
    "online": "#34d27b",
    "line": "#272d3f",
    "button": "#2a3045",
    "button_hover": "#353c57",
}

CONTRACTIONS = {
    "what's": "what is",
    "who's": "who is",
    "how's": "how is",
    "where's": "where is",
    "that's": "that is",
    "it's": "it is",
    "i'm": "i am",
    "you're": "you are",
    "i've": "i have",
    "i'll": "i will",
    "let's": "let us",
    "don't": "do not",
    "doesn't": "does not",
    "didn't": "did not",
    "isn't": "is not",
    "wasn't": "was not",
    "couldn't": "could not",
    "can't": "not",
    "cannot": "not",
    "won't": "will not",
}

QUESTION_WORDS = {"what", "who", "why", "how", "when", "where", "which"}
KEEP_WORDS = QUESTION_WORDS | {"you", "your", "not", "no", "can"}
WEAK_WORDS = QUESTION_WORDS | {"you", "your"}
NOT_NAMES = {"later", "back", "tomorrow", "please"}
MATCH_THRESHOLD = 0.55


def download_nltk_data():
    needed = [
        ("tokenizers/punkt_tab", "punkt_tab"),
        ("tokenizers/punkt", "punkt"),
        ("corpora/stopwords", "stopwords"),
        ("corpora/wordnet", "wordnet"),
        ("corpora/omw-1.4", "omw-1.4"),
    ]
    for path, package in needed:
        try:
            nltk.data.find(path)
        except LookupError:
            nltk.download(package, quiet=True)


class ChatEngine:
    def __init__(self, intents_path):
        with open(intents_path, encoding="utf-8") as file:
            data = json.load(file)
        self.bot_name = data["bot_name"]
        self.fallback_responses = data["fallback_responses"]
        self.responses = {}
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words("english")) - KEEP_WORDS
        self.pattern_bank = []
        self.vocabulary = set()
        for intent in data["intents"]:
            self.responses[intent["tag"]] = intent["responses"]
            for pattern in intent["patterns"]:
                pattern_tokens = set(self.preprocess(pattern, fix_typos=False))
                if pattern_tokens:
                    self.pattern_bank.append((intent["tag"], pattern_tokens))
                    self.vocabulary.update(pattern_tokens)
        self.reset()

    def reset(self):
        self.user_name = None
        self.last_reply = None
        self.unused_replies = {}

    def lemmatize(self, word):
        base_form = self.lemmatizer.lemmatize(word, pos="v")
        return self.lemmatizer.lemmatize(base_form, pos="n")

    def fix_spelling(self, word):
        if word in self.vocabulary or len(word) < 5:
            return word
        closest_word = word
        smallest_distance = 2
        for known_word in self.vocabulary:
            if abs(len(known_word) - len(word)) > 1:
                continue
            distance = edit_distance(word, known_word)
            if distance < smallest_distance:
                smallest_distance = distance
                closest_word = known_word
        return closest_word

    def preprocess(self, text, fix_typos=True):
        text = text.lower().replace("’", "'")
        for short_form, full_form in CONTRACTIONS.items():
            text = text.replace(short_form, full_form)
        text = text.replace("'s", "")
        text = re.sub(r"[^a-z0-9\s]", " ", text)
        clean_tokens = []
        for token in word_tokenize(text):
            if not token.isalnum():
                continue
            lemma = self.lemmatize(token)
            if token in self.stop_words or lemma in self.stop_words:
                continue
            if fix_typos:
                lemma = self.fix_spelling(lemma)
            clean_tokens.append(lemma)
        return clean_tokens

    def find_name(self, text):
        match = re.search(
            r"\b(?:my name is|call me|i am called|you can call me)\s+([a-zA-Z]+)",
            text,
            re.IGNORECASE,
        )
        if not match:
            return None
        name = match.group(1).lower()
        if name in self.stop_words or name in NOT_NAMES:
            return None
        return name.capitalize()

    def find_intent(self, user_tokens):
        user_set = set(user_tokens)
        best_tag = None
        best_rank = (0, 0)
        for tag, pattern_set in self.pattern_bank:
            common_words = user_set & pattern_set
            if not common_words:
                continue
            if not (common_words - WEAK_WORDS) and (pattern_set - WEAK_WORDS):
                continue
            score = 2 * len(common_words) / (len(user_set) + len(pattern_set))
            if len(pattern_set) >= 2 and pattern_set <= user_set:
                score = max(score, 0.75)
            rank = (score, len(common_words - WEAK_WORDS))
            if rank > best_rank:
                best_rank = rank
                best_tag = tag
        if best_rank[0] >= MATCH_THRESHOLD:
            return best_tag
        return None

    def pick_reply(self, tag, replies):
        pool = self.unused_replies.get(tag)
        if not pool:
            pool = replies[:]
            random.shuffle(pool)
            if len(pool) > 1 and pool[-1] == self.last_reply:
                pool[0], pool[-1] = pool[-1], pool[0]
            self.unused_replies[tag] = pool
        reply = pool.pop()
        self.last_reply = reply
        return reply

    def fill_placeholders(self, reply):
        now = datetime.now()
        reply = reply.replace("{time}", now.strftime("%I:%M %p"))
        reply = reply.replace("{date}", now.strftime("%A, %d %B %Y"))
        return reply.replace("{name}", self.user_name or "friend")

    def get_reply(self, user_text):
        name = self.find_name(user_text)
        if name:
            self.user_name = name
            tag = "set_name"
        else:
            tag = self.find_intent(self.preprocess(user_text))
        if tag is None:
            return self.pick_reply("fallback", self.fallback_responses)
        if tag == "set_name" and not name:
            return "I'd love to know your name. Just say something like 'my name is Asha'."
        if tag == "get_name" and self.user_name is None:
            return "I don't know your name yet. Tell me with 'my name is ...' and I'll remember it."
        reply = self.pick_reply(tag, self.responses[tag])
        return self.fill_placeholders(reply)


class ChatWindow:
    def __init__(self, root, engine):
        self.root = root
        self.engine = engine
        self.bubbles = []
        self.pending_replies = []
        self.wrap_width = 380
        self.setup_window()
        self.build_header()
        self.build_input_bar()
        self.build_chat_area()
        self.show_welcome()

    def setup_window(self):
        self.root.title(f"{self.engine.bot_name} - AI Chatbot")
        self.root.configure(bg=COLORS["window"])
        width, height = 520, 720
        x = max((self.root.winfo_screenwidth() - width) // 2, 0)
        y = max((self.root.winfo_screenheight() - height) // 2 - 20, 0)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        self.root.minsize(400, 520)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Chat.Vertical.TScrollbar",
            background="#2f364d",
            troughcolor=COLORS["chat"],
            bordercolor=COLORS["chat"],
            arrowcolor=COLORS["muted"],
            lightcolor="#2f364d",
            darkcolor="#2f364d",
        )
        style.map("Chat.Vertical.TScrollbar", background=[("active", "#3d4766")])

    def make_button(self, parent, text, command, color, hover_color):
        button = tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg="white",
            activebackground=hover_color,
            activeforeground="white",
            relief="flat",
            bd=0,
            padx=16,
            pady=7,
            cursor="hand2",
            font=("Segoe UI", 10, "bold"),
        )
        button.bind("<Enter>", lambda event: button.config(bg=hover_color))
        button.bind("<Leave>", lambda event: button.config(bg=color))
        return button

    def build_header(self):
        header = tk.Frame(self.root, bg=COLORS["header"])
        header.pack(side="top", fill="x")

        avatar = tk.Canvas(header, width=46, height=46, bg=COLORS["header"], highlightthickness=0)
        avatar.create_oval(3, 3, 43, 43, fill=COLORS["accent"], outline="")
        avatar.create_text(23, 23, text="N", fill="white", font=("Segoe UI", 16, "bold"))
        avatar.pack(side="left", padx=(16, 10), pady=12)

        title_box = tk.Frame(header, bg=COLORS["header"])
        title_box.pack(side="left")
        tk.Label(
            title_box,
            text=self.engine.bot_name,
            bg=COLORS["header"],
            fg=COLORS["text"],
            font=("Segoe UI", 13, "bold"),
        ).pack(anchor="w")

        status_row = tk.Frame(title_box, bg=COLORS["header"])
        status_row.pack(anchor="w")
        dot = tk.Canvas(status_row, width=12, height=12, bg=COLORS["header"], highlightthickness=0)
        dot.create_oval(2, 2, 10, 10, fill=COLORS["online"], outline="")
        dot.pack(side="left", padx=(0, 5))
        self.status_label = tk.Label(
            status_row,
            text="Online",
            bg=COLORS["header"],
            fg=COLORS["online"],
            font=("Segoe UI", 9),
        )
        self.status_label.pack(side="left")

        clear_button = self.make_button(
            header, "Clear chat", self.clear_chat, COLORS["button"], COLORS["button_hover"]
        )
        clear_button.pack(side="right", padx=16)

        tk.Frame(self.root, bg=COLORS["line"], height=1).pack(side="top", fill="x")

    def build_input_bar(self):
        bar = tk.Frame(self.root, bg=COLORS["input_bar"])
        bar.pack(side="bottom", fill="x")
        tk.Frame(self.root, bg=COLORS["line"], height=1).pack(side="bottom", fill="x")

        self.entry = tk.Entry(
            bar,
            bg=COLORS["entry"],
            fg=COLORS["text"],
            insertbackground=COLORS["text"],
            relief="flat",
            font=("Segoe UI", 11),
            highlightthickness=1,
            highlightbackground=COLORS["line"],
            highlightcolor=COLORS["accent"],
        )
        self.entry.pack(side="left", fill="x", expand=True, padx=(16, 10), pady=14, ipady=9)
        self.entry.bind("<Return>", self.send_message)

        send_button = self.make_button(
            bar, "Send", self.send_message, COLORS["accent"], COLORS["accent_hover"]
        )
        send_button.pack(side="right", padx=(0, 16), pady=14)
        self.entry.focus_set()

    def build_chat_area(self):
        container = tk.Frame(self.root, bg=COLORS["chat"])
        container.pack(side="top", fill="both", expand=True)

        self.canvas = tk.Canvas(
            container, bg=COLORS["chat"], highlightthickness=0, yscrollincrement=20
        )
        scrollbar = ttk.Scrollbar(
            container,
            orient="vertical",
            command=self.canvas.yview,
            style="Chat.Vertical.TScrollbar",
        )
        self.canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.chat_frame = tk.Frame(self.canvas, bg=COLORS["chat"])
        self.chat_window = self.canvas.create_window((0, 0), window=self.chat_frame, anchor="nw")
        self.chat_frame.bind("<Configure>", self.update_scroll_region)
        self.canvas.bind("<Configure>", self.resize_chat_frame)
        self.root.bind_all("<MouseWheel>", self.scroll_with_mouse)

    def update_scroll_region(self, event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def resize_chat_frame(self, event):
        self.canvas.itemconfig(self.chat_window, width=event.width)
        new_wrap_width = max(220, int(event.width * 0.68))
        if new_wrap_width != self.wrap_width:
            self.wrap_width = new_wrap_width
            for bubble in self.bubbles:
                bubble.config(wraplength=new_wrap_width)

    def scroll_with_mouse(self, event):
        if self.chat_frame.winfo_height() > self.canvas.winfo_height():
            direction = -1 if event.delta > 0 else 1
            self.canvas.yview_scroll(direction * 2, "units")

    def scroll_to_bottom(self):
        self.root.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        self.canvas.yview_moveto(1.0)

    def add_message(self, sender, text):
        is_user = sender == "user"
        side = "right" if is_user else "left"
        anchor = "e" if is_user else "w"
        bubble_color = COLORS["user_bubble"] if is_user else COLORS["bot_bubble"]
        sender_name = "You" if is_user else self.engine.bot_name

        row = tk.Frame(self.chat_frame, bg=COLORS["chat"])
        row.pack(fill="x", padx=16, pady=8)
        holder = tk.Frame(row, bg=COLORS["chat"])
        holder.pack(side=side)

        tk.Label(
            holder,
            text=sender_name,
            bg=COLORS["chat"],
            fg=COLORS["muted"],
            font=("Segoe UI", 8, "bold"),
        ).pack(anchor=anchor)

        bubble = tk.Label(
            holder,
            text=text,
            bg=bubble_color,
            fg="white" if is_user else COLORS["text"],
            font=("Segoe UI", 11),
            justify="left",
            wraplength=self.wrap_width,
            padx=14,
            pady=9,
        )
        bubble.pack(anchor=anchor, pady=(2, 2))
        self.bubbles.append(bubble)

        tk.Label(
            holder,
            text=datetime.now().strftime("%I:%M %p"),
            bg=COLORS["chat"],
            fg=COLORS["muted"],
            font=("Segoe UI", 8),
        ).pack(anchor=anchor)

        self.scroll_to_bottom()

    def show_welcome(self):
        self.add_message(
            "bot",
            f"Hi! I'm {self.engine.bot_name}. Ask me about Python, AI, technology, "
            "studies or motivation, or just chat. Type 'help' to see what I can do.",
        )

    def send_message(self, event=None):
        user_text = self.entry.get().strip()
        if not user_text:
            return
        self.entry.delete(0, tk.END)
        self.add_message("user", user_text)
        self.status_label.config(text="typing...")
        job = self.root.after(700, self.deliver_reply, user_text)
        self.pending_replies.append(job)

    def deliver_reply(self, user_text):
        self.pending_replies.pop(0)
        reply = self.engine.get_reply(user_text)
        self.add_message("bot", reply)
        if not self.pending_replies:
            self.status_label.config(text="Online")

    def clear_chat(self):
        if not messagebox.askyesno("Clear chat", "Do you want to delete the whole conversation?"):
            return
        for job in self.pending_replies:
            self.root.after_cancel(job)
        self.pending_replies = []
        for row in self.chat_frame.winfo_children():
            row.destroy()
        self.bubbles = []
        self.engine.reset()
        self.status_label.config(text="Online")
        self.show_welcome()
        self.entry.focus_set()


def main():
    try:
        download_nltk_data()
        engine = ChatEngine(INTENTS_FILE)
    except (LookupError, OSError, ValueError, KeyError) as error:
        print(f"Startup error: {error}")
        error_root = tk.Tk()
        error_root.withdraw()
        messagebox.showerror(
            "Startup error",
            "The chatbot could not start.\n\n"
            "Check that intents.json is in the same folder and that NLTK data is installed.\n"
            "Run once with internet, or use:\n"
            "python -m nltk.downloader punkt punkt_tab stopwords wordnet omw-1.4",
        )
        error_root.destroy()
        return
    root = tk.Tk()
    ChatWindow(root, engine)
    root.mainloop()


if __name__ == "__main__":
    main()
