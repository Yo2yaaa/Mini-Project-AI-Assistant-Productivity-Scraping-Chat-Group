import streamlit as st
import re
from collections import Counter

# ======================
# CONFIG
# ======================
DECISION_MAKER = "Kiks Ti022"
NOISE_WORDS = ["ok", "oke", "sip", "wkwk", "haha", "iya", "👍", "😂"]

# ======================
# HELPERS
# ======================
def is_noise(text):
    t = text.lower().strip()
    return t in NOISE_WORDS or len(t.split()) <= 2

def parse_chat(lines):
    messages = []
    pattern = r"\[(.*?)\] (.*?): (.*)"

    for line in lines:
        match = re.match(pattern, line)
        if match:
            time, sender, text = match.groups()
            messages.append({
                "time": time,
                "sender": sender,
                "text": text.strip()
            })
    return messages

def analyze(messages):
    decisions = []
    deadlines = []
    questions = []
    unanswered = []

    decision_keywords = ["fix", "jadi", "disepakati", "final"]
    deadline_keywords = ["deadline", "besok", "lusa", "tanggal", "jam"]

    for i, msg in enumerate(messages):
        text = msg["text"].lower()

        if is_noise(text):
            continue

        # keputusan
        if any(k in text for k in decision_keywords):
            decisions.append(msg)

        # deadline
        if any(k in text for k in deadline_keywords):
            deadlines.append(msg)

        # pertanyaan
        if "?" in text:
            questions.append((i, msg))

    # cek pertanyaan belum dijawab
    for idx, q in questions:
        answered = False
        for next_msg in messages[idx+1:idx+4]:
            if not is_noise(next_msg["text"]):
                answered = True
                break
        if not answered:
            unanswered.append(q)

    return decisions, deadlines, unanswered

# ======================
# STREAMLIT UI
# ======================
st.set_page_config(page_title="WA Chat Summarizer", layout="wide")

st.title("📊 WhatsApp Group Chat Summarizer")
st.caption("Fokus ke keputusan, deadline, dan pertanyaan penting")

uploaded = st.file_uploader("Upload file chat WhatsApp (.txt)", type="txt")

if uploaded:
    lines = uploaded.read().decode("utf-8").splitlines()
    messages = parse_chat(lines)

    decisions, deadlines, unanswered = analyze(messages)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.subheader("📌 Keputusan")
        for d in decisions:
            highlight = "🔥" if d["sender"] == DECISION_MAKER else ""
            st.markdown(f"- **{d['sender']}** {highlight}: {d['text']}")

    with col2:
        st.subheader("⏰ Deadline")
        for d in deadlines:
            st.markdown(f"- **{d['sender']}**: {d['text']}")

    with col3:
        st.subheader("❓ Pertanyaan Belum Dijawab")
        for q in unanswered:
            st.markdown(f"- **{q['sender']}**: {q['text']}")

    # Statistik
    st.divider()
    st.subheader("📈 Statistik")

    senders = Counter([m["sender"] for m in decisions])
    st.write("Pengambil keputusan terbanyak:")
    st.json(senders)
