import streamlit as st
import json
import random
from copy import deepcopy

# ===============================================
# CONFIG
# ===============================================

st.set_page_config(
    page_title="CBT Nanoteknologi Kemasan",
    page_icon="📦",
    layout="wide"
)

# ===============================================
# LOAD QUESTION
# ===============================================

@st.cache_data
def load_questions():

    with open("questions.json", encoding="utf-8") as f:
        data = json.load(f)

    return data


questions = deepcopy(load_questions())

# ===============================================
# SHUFFLE QUESTION + OPTION
# ===============================================

if "quiz" not in st.session_state:

    random.shuffle(questions)

    for q in questions:

        correct = q["answer"]

        option = q["options"][:]

        random.shuffle(option)

        q["options"] = option

        q["answer"] = correct

    st.session_state.quiz = questions

# ===============================================
# LOGIN
# ===============================================

if "login" not in st.session_state:
    st.session_state.login = False

if not st.session_state.login:

    st.title("📦 CBT Nanoteknologi Kemasan")

    st.markdown("---")

    st.subheader("Data Peserta")

    nama = st.text_input("Nama")

    if st.button("Mulai"):

        if nama == "":

            st.warning("Masukkan nama terlebih dahulu.")

            st.stop()

        st.session_state.nama = nama
        st.session_state.login = True
        st.session_state.current = 0
        st.session_state.answer = {}

        st.rerun()

    st.stop()

# ===============================================
# SHORTCUT
# ===============================================

quiz = st.session_state.quiz
current = st.session_state.current

total = len(quiz)

# ===============================================
# HEADER
# ===============================================

st.title("📦 CBT Nanoteknologi Kemasan")

col1, col2 = st.columns([3,1])

with col1:

    st.write(f"**Peserta :** {st.session_state.nama}")

with col2:

    answered = len(st.session_state.answer)

    st.metric(
        "Progress",
        f"{answered}/{total}"
    )

progress = answered/total

st.progress(progress)

st.divider()

# ===============================================
# SIDEBAR
# ===============================================

with st.sidebar:

    st.header("Navigasi")

    cols = st.columns(5)

    for i in range(total):

        icon = "⚪"

        if i in st.session_state.answer:

            icon = "🟢"

        if cols[i%5].button(

            f"{icon}\n{i+1}",

            key=f"nav{i}",

            use_container_width=True

        ):

            st.session_state.current = i

            st.rerun()

# ===============================================
# QUESTION
# ===============================================

question = quiz[current]

st.subheader(f"Soal {current+1} dari {total}")

st.write(question["question"])

# ===============================================
# RADIO
# ===============================================

saved_answer = st.session_state.answer.get(current)

try:
    default = question["options"].index(saved_answer)
except (ValueError, TypeError):
    default = None

selected = st.radio(
    "Pilih Jawaban",
    question["options"],
    index=default,
    key=f"radio_{current}"
)

# ===============================================
# SAVE
# ===============================================

st.session_state.answer[current] = selected

st.divider()

# ===============================================
# BUTTON
# ===============================================

left, middle, right = st.columns([1,2,1])

with left:

    if current != 0:

        if st.button("⬅ Sebelumnya", use_container_width=True):

            st.session_state.current -= 1

            st.rerun()

with right:

    if current != total-1:

        if st.button("Selanjutnya ➜", use_container_width=True):

            st.session_state.current += 1

            st.rerun()

st.divider()

st.info(
"""
🟢 = Sudah dijawab

⚪ = Belum dijawab

Gunakan sidebar untuk berpindah soal.
"""
)

# =====================================================
# SUBMIT
# =====================================================

st.divider()

answered = len(st.session_state.answer)
remaining = total - answered

col1, col2 = st.columns([3,1])

with col1:
    st.write(f"**Soal dijawab :** {answered}/{total}")

with col2:

    submit = st.button(
        "✅ Submit",
        use_container_width=True
    )

if submit:

    score = 0

    result = []

    for i, q in enumerate(quiz):

        user = st.session_state.answer.get(i)

        correct = q["answer"]

        status = user == correct

        if status:
            score += 1

        result.append(status)

    st.session_state.result = result
    st.session_state.score = score
    st.session_state.finish = True

    st.rerun()

# =====================================================
# RESULT PAGE
# =====================================================

if st.session_state.get("finish", False):

    st.balloons()

    st.title("🎉 Hasil CBT")

    score = st.session_state.score

    percent = score / total * 100

    st.metric(
        "Nilai",
        f"{percent:.1f}"
    )

    benar = score
    salah = total - score

    c1, c2, c3 = st.columns(3)

    c1.metric("Benar", benar)
    c2.metric("Salah", salah)
    c3.metric("Persentase", f"{percent:.1f}%")

    st.progress(percent/100)

    # ==========================
    # GRADE
    # ==========================

    if percent >= 90:
        grade = "A"

    elif percent >= 80:
        grade = "B"

    elif percent >= 70:
        grade = "C"

    elif percent >= 60:
        grade = "D"

    else:
        grade = "E"

    st.header(f"Grade : {grade}")

    st.divider()

    st.header("Review Jawaban")

    for i, q in enumerate(quiz):

        user = st.session_state.answer.get(i)

        benar = user == q["answer"]

        with st.expander(f"Soal {i+1}"):

            st.write(q["question"])

            if benar:

                st.success("✅ Benar")

            else:

                st.error("❌ Salah")

            st.write("Jawaban Anda :", user)
            st.write("Jawaban Benar :", q["answer"])

    st.divider()

    c1, c2 = st.columns(2)

    with c1:

        if st.button("🔄 Kerjakan Lagi", use_container_width=True):

            del st.session_state.quiz
            del st.session_state.answer
            del st.session_state.current

            if "finish" in st.session_state:
                del st.session_state.finish

            if "score" in st.session_state:
                del st.session_state.score

            st.rerun()

    with c2:

        if st.button("🚪 Keluar", use_container_width=True):

            for key in list(st.session_state.keys()):
                del st.session_state[key]

            st.rerun()

    st.stop()