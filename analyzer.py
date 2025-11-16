import tkinter as tk
from tkinter import messagebox
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pyttsx3
import threading
import csv
import os
import speech_recognition as sr

# ---------------- SENTIMENT + TTS ----------------
analyzer = SentimentIntensityAnalyzer()
engine = pyttsx3.init()
tts_lock = threading.Lock()

def speak_threaded(text):
    """Non-blocking TTS that always speaks"""
    def run():
        with tts_lock:
            engine.stop()
            engine.say(text)
            engine.runAndWait()
    threading.Thread(target=run, daemon=True).start()

# ---------------- GLOBALS ----------------
first_speech_alert = True
last_analysis = {"text": "", "label": "", "pos": 0, "neu": 0, "neg": 0}
csv_file_path = os.path.join(os.getcwd(), "sentiment_results.csv")
if os.path.exists(csv_file_path):
    os.remove(csv_file_path)

# ---------------- MAIN WINDOW ----------------
root = tk.Tk()
root.title("AI Sentiment Analyzer")
root.geometry("1000x760")
root.configure(bg="#121214")

container = tk.Frame(root, bg="#121214")
container.pack(fill="both", expand=True)

# HEADER
header = tk.Label(container, text="AI Sentiment Analyzer",
                  font=("Segoe UI", 30, "bold"), bg="#121214", fg="#C08EFF")
header.pack(pady=(18, 12))

# INPUT LABEL
input_label = tk.Label(container, text="Type your sentence here:",
                       font=("Segoe UI", 14), bg="#121214", fg="#F6F8F4")
input_label.pack(anchor="w", padx=42)

# INPUT BOX
input_box = tk.Text(container, height=4, font=("Segoe UI", 14),
                    bg="#1E1E2F", fg="#DDDDDD", bd=0, relief="flat",
                    insertbackground="#C08EFF", wrap="word")
input_box.pack(padx=40, pady=(8, 18), fill="x")

# PLACEHOLDER LOGIC
placeholder = "Type your sentence here..."
input_box.insert("1.0", placeholder)
input_box.config(fg="gray")

def clear_placeholder(event=None):
    if input_box.get("1.0", "end-1c") == placeholder:
        input_box.delete("1.0", "end")
        input_box.config(fg="#DDDDDD")

def restore_placeholder(event=None):
    if input_box.get("1.0", "end-1c").strip() == "":
        input_box.insert("1.0", placeholder)
        input_box.config(fg="gray")

input_box.bind("<FocusIn>", clear_placeholder)
input_box.bind("<FocusOut>", restore_placeholder)

# BUTTONS
btn_frame = tk.Frame(container, bg="#121214")
btn_frame.pack(pady=(0, 10))

def style_button(btn):
    btn.config(font=("Segoe UI", 14, "bold"), bg="#C08EFF", fg="#121214",
               activebackground="#9a55e2", activeforeground="white",
               bd=0, relief="flat", padx=22, pady=10, cursor="hand2")

analyze_btn = tk.Button(btn_frame, text="Analyze Sentiment")
clear_btn = tk.Button(btn_frame, text="Clear Text")
export_btn = tk.Button(btn_frame, text="Export CSV")
speak_btn = tk.Button(btn_frame, text="Speak")

for b in (analyze_btn, clear_btn, export_btn, speak_btn):
    style_button(b)

analyze_btn.grid(row=0, column=0, padx=12)
clear_btn.grid(row=0, column=1, padx=12)
export_btn.grid(row=0, column=2, padx=12)
speak_btn.grid(row=0, column=3, padx=12)

# ---------------- MAIN CONTENT FRAMES ----------------
content_frame = tk.Frame(container, bg="#121214")
content_frame.pack(fill="both", expand=True, padx=20, pady=(6, 20))

left_frame = tk.Frame(content_frame, bg="#121214")
right_frame = tk.Frame(content_frame, bg="#121214")

left_frame.pack(side="left", fill="both", expand=True, padx=(10, 8), pady=8)
right_frame.pack(side="right", fill="both", padx=(8, 20), pady=8)

# ------------ LEFT PANEL: RESULT CARD ------------
result_card = tk.Frame(left_frame, bg="#141214")
result_card.pack(fill="both", expand=True, padx=20, pady=12)

result_label = tk.Label(result_card, text="", font=("Segoe UI", 22, "bold"),
                        bg="#141214", fg="#FFFFFF")
result_label.pack(pady=(36, 6))

emoji_label = tk.Label(result_card, text="", font=("Segoe UI Emoji", 92),
                       bg="#141214", fg="#FFD580")
emoji_label.pack(pady=(6, 24))

score_frame = tk.Frame(result_card, bg="#141214")
score_frame.pack(pady=(6, 24))

pos_label = tk.Label(score_frame, text="", font=("Segoe UI", 12, "bold"),
                     bg="#141214", fg="#A7FFCB")
neu_label = tk.Label(score_frame, text="", font=("Segoe UI", 12, "bold"),
                     bg="#141214", fg="#FFD580")
neg_label = tk.Label(score_frame, text="", font=("Segoe UI", 12, "bold"),
                     bg="#141214", fg="#FF9B9B")

pos_label.grid(row=0, column=0, padx=10)
neu_label.grid(row=0, column=1, padx=10)
neg_label.grid(row=0, column=2, padx=10)

# ------------ RIGHT PANEL: DONUT PIE CHART ------------
fig = plt.Figure(figsize=(5.8, 5.8), dpi=130, facecolor="#121214")
ax = fig.add_subplot(111)

canvas = FigureCanvasTkAgg(fig, master=right_frame)
canvas.get_tk_widget().pack(fill="both", expand=True)

colors = ["#7B1FA2", "#FFD580", "#D32F2F"]

def draw_initial_pie():
    ax.clear()
    ax.pie([33, 34, 33], labels=["Positive", "Neutral", "Negative"],
           startangle=90, colors=colors, autopct="%1.0f%%",
           pctdistance=0.72, labeldistance=1.05,
           wedgeprops={'edgecolor': '#121214', 'linewidth': 2},
           textprops={"fontsize": 14, "weight": "bold", "color": "white"})

    ax.axis("equal")
    center = plt.Circle((0, 0), 0.45, fc="#121214")
    ax.add_artist(center)
    canvas.draw()

draw_initial_pie()

def draw_sentiment_pie(label):
    if label == "Positive":
        values = [70, 20, 10]
    elif label == "Negative":
        values = [12, 20, 68]
    else:
        values = [20, 60, 20]

    ax.clear()
    ax.pie(values, labels=["Positive", "Neutral", "Negative"],
           startangle=90, colors=colors, autopct="%1.0f%%",
           pctdistance=0.72, labeldistance=1.05,
           explode=(0.04, 0.02, 0.04),
           wedgeprops={'edgecolor': '#121214', 'linewidth': 2},
           textprops={"fontsize": 14, "weight": "bold", "color": "white"})

    ax.axis("equal")
    center = plt.Circle((0, 0), 0.45, fc="#121214")
    ax.add_artist(center)
    canvas.draw()

# ---------------- KEYWORD HELP ----------------
positive_keywords = ["good", "great", "excellent", "amazing", "awesome",
                     "perfect", "fantastic", "love", "nice", "solved", "quickly"]
negative_keywords = ["bad", "terrible", "awful", "slow", "cold", "horrible",
                     "poor", "nightmare", "issue", "buggy", "fail","needs improvement"]

# ---------------- ANALYZE BUTTON ----------------
def analyze_sentiment():
    global last_analysis
    text = input_box.get("1.0", "end-1c").strip()
    
    if not text or text == placeholder:
        messagebox.showwarning("Empty Input", "Please type something to analyze!")
        return

    scores = analyzer.polarity_scores(text)
    compound = scores["compound"]
    t = text.lower()

    keyword_pos = any(w in t for w in positive_keywords)
    keyword_neg = any(w in t for w in negative_keywords)

    # ---- NEGATION FIX ----
    negated_positive = any(
        (neg + w) in t
        for neg in ["not ", "no ", "never "]
        for w in positive_keywords
    )
    negated_negative = any(
        (neg + w) in t
        for neg in ["not ", "no ", "never "]
        for w in negative_keywords
    )

    # ---- DECISION LOGIC ----
    if negated_positive:
        label, emoji = "Negative", "😡"
    elif negated_negative:
        label, emoji = "Positive", "😊"
    elif keyword_pos and not keyword_neg:
        label, emoji = "Positive", "😊"
    elif keyword_neg and not keyword_pos:
        label, emoji = "Negative", "😡"
    else:
        if compound >= 0.35:
            label, emoji = "Positive", "😊"
        elif compound <= -0.35:
            label, emoji = "Negative", "😡"
        else:
            label, emoji = "Neutral", "😐"

    result_label.config(text=f"Sentiment: {label}")
    emoji_label.config(text=emoji)

    pos_label.config(text=f"Positive {scores['pos']*100:.2f}%")
    neu_label.config(text=f"Neutral {scores['neu']*100:.2f}%")
    neg_label.config(text=f"Negative {scores['neg']*100:.2f}%")

    draw_sentiment_pie(label)

    speak_threaded(f"The sentiment is {label}")

    last_analysis = {
        "text": text,
        "label": label,
        "pos": scores['pos']*100,
        "neu": scores['neu']*100,
        "neg": scores['neg']*100
    }

# ---------------- CLEAR ----------------
def clear_text():
    input_box.delete("1.0", "end")
    input_box.insert("1.0", placeholder)
    input_box.config(fg="gray")
    result_label.config(text="")
    emoji_label.config(text="")
    pos_label.config(text="")
    neu_label.config(text="")
    neg_label.config(text="")
    draw_initial_pie()

# ---------------- EXPORT CSV ----------------
def export_csv():
    if not last_analysis["text"]:
        messagebox.showwarning("No Data", "Analyze something first!")
        return

    new = not os.path.exists(csv_file_path)

    with open(csv_file_path, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["Text", "Sentiment", "Positive %", "Neutral %", "Negative %"])
        w.writerow([
            last_analysis["text"], last_analysis["label"],
            last_analysis["pos"], last_analysis["neu"], last_analysis["neg"]
        ])

    messagebox.showinfo("Exported", "Data saved to sentiment_results.csv")

# ---------------- SPEECH-TO-TEXT ----------------
def speech_to_text():
    global first_speech_alert

    def run():
        global first_speech_alert
        r = sr.Recognizer()
        with sr.Microphone() as source:
            if first_speech_alert:
                messagebox.showinfo("Speak Now", "Please speak your sentence clearly.")
                first_speech_alert = False
            r.adjust_for_ambient_noise(source, duration=0.7)
            try:
                audio = r.listen(source, phrase_time_limit=6)
                text = r.recognize_google(audio)
                input_box.delete("1.0", "end")
                input_box.insert("1.0", text)
                input_box.config(fg="#DDDDDD")
                analyze_sentiment()
            except sr.UnknownValueError:
                messagebox.showerror("Error", "Could not understand you.")
            except sr.RequestError:
                messagebox.showerror("Error", "Speech service unavailable.")
            except Exception as e:
                messagebox.showerror("Error", str(e))

    threading.Thread(target=run, daemon=True).start()

# BUTTON COMMANDS
analyze_btn.config(command=analyze_sentiment)
clear_btn.config(command=clear_text)
export_btn.config(command=export_csv)
speak_btn.config(command=speech_to_text)

root.mainloop()
