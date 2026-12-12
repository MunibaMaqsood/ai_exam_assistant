import uuid

import streamlit as st

from core import database, generators

from . import common


def grade(quiz, choices, written):
    """Mark the quiz. MCQs are marked locally, short answers by the AI."""
    results, score = [], 0.0
    for q, choice in zip(quiz["mcqs"], choices):
        correct = choice == q["correct_index"]
        score += correct
        results.append({"score": float(correct), "feedback": q["explanation"]})
    for q, answer in zip(quiz["short"], written):
        result = generators.grade_short_answer(q["question"], q["model_answer"], answer)
        score += result["score"]
        results.append(result)
    return results, score


def render():
    st.title("🏆 Quiz")
    doc_ids = common.selected_documents()
    with st.expander("New quiz settings", expanded="quiz" not in st.session_state):
        a, b, c = st.columns(3)
        difficulty = a.selectbox("Difficulty", ["Easy", "Medium", "Hard"], index=1)
        n_mcq = b.number_input("Multiple-choice questions", 1, 15, 5)
        n_short = c.number_input("Short-answer questions", 0, 5, 2)
        topic, first, last = common.scope_controls("quiz")
        if st.button("Create quiz", type="primary"):
            def make():
                material, _ = generators.build_context(doc_ids, topic, first, last)
                return {"id": uuid.uuid4().hex,
                        "mcqs": generators.mcqs(material, int(n_mcq), difficulty),
                        "short": generators.short_questions(material, int(n_short), difficulty)}
            if result := common.run_safely("Preparing your quiz…", make):
                st.session_state.quiz = result
                st.session_state.pop("quiz_results", None)
                st.rerun()

    quiz = st.session_state.get("quiz")
    if not quiz:
        return
    done = "quiz_results" in st.session_state
    total = len(quiz["mcqs"]) + len(quiz["short"])
    with st.form(f"form_{quiz['id']}"):
        choices, written = [], []
        for n, q in enumerate(quiz["mcqs"], 1):
            choices.append(st.radio(f"**{n}. {q['question']}**", range(4), index=None,
                                    format_func=q["options"].__getitem__,
                                    key=f"{quiz['id']}_m{n}", disabled=done))
        for n, q in enumerate(quiz["short"], len(quiz["mcqs"]) + 1):
            written.append(st.text_area(f"**{n}. {q['question']}**",
                                        key=f"{quiz['id']}_s{n}", disabled=done))
        submitted = st.form_submit_button("Submit answers", type="primary", disabled=done)

    if submitted and not done:
        result = common.run_safely("Marking your answers…", grade, quiz, choices, written)
        if result:
            st.session_state.quiz_results = result
            database.add_quiz_result(result[1], total)
            st.rerun()

    if done:
        results, score = st.session_state.quiz_results
        st.subheader(f"Your score: {score:g} / {total}  ({100 * score / total:.0f}%)")
        st.progress(score / total)
        correct = [q["options"][q["correct_index"]] for q in quiz["mcqs"]]
        correct += [q["model_answer"] for q in quiz["short"]]
        for n, (q, answer, r) in enumerate(zip(quiz["mcqs"] + quiz["short"], correct, results), 1):
            icon = "✅" if r["score"] == 1 else "🟡" if r["score"] else "❌"
            with st.expander(f"{icon} Question {n}", expanded=r["score"] < 1):
                st.markdown(q["question"])
                st.markdown(f"**Correct answer:** {answer}")
                st.markdown(r["feedback"])
                st.caption(q["page_reference"])
