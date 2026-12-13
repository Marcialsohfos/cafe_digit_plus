"""Affichage d'un quiz question par question (apprenant et aperçu admin)."""
import json
import streamlit as st
from i18n import t


def options_of(q):
    if q["options"]:
        return json.loads(q["options"])
    if q["type"] == "TRUE_FALSE":
        return [{"id": "true", "text": t("Vrai", "True")}, {"id": "false", "text": t("Faux", "False")}]
    return []


def stepper(questions, prefix):
    """Retourne (réponses, True si l'on est à la dernière question)."""
    answers = st.session_state.setdefault(f"{prefix}_ans", {})
    n = len(questions)
    i = min(st.session_state.get(f"{prefix}_i", 0), n - 1)
    q = questions[i]
    qid, key = q["id"], f"{prefix}_{q['id']}"
    st.progress((i + 1) / n, text=f"Question {i + 1} / {n}")
    st.markdown(f"**{q['prompt']}**")
    opts = options_of(q)
    if q["type"] in ("MCQ_SINGLE", "TRUE_FALSE"):
        ids = [o["id"] for o in opts]
        texts = {o["id"]: o["text"] for o in opts}
        old = answers.get(qid)
        answers[qid] = st.radio(t("Choisissez une réponse", "Pick one answer"), ids, format_func=texts.get,
                                index=ids.index(old) if old in ids else None, key=key)
    elif q["type"] == "MCQ_MULTI":
        st.caption(t("Plusieurs réponses possibles", "Several answers possible"))
        answers[qid] = [o["id"] for o in opts if st.checkbox(
            o["text"], value=o["id"] in answers.get(qid, []), key=f"{key}_{o['id']}")]
    else:
        answers[qid] = st.text_input(t("Votre réponse", "Your answer"), value=answers.get(qid, ""), key=key)
    a, b = st.columns(2)
    if a.button(t("Précédente", "Previous"), disabled=i == 0, key=f"{prefix}_prev"):
        st.session_state[f"{prefix}_i"] = i - 1
        st.rerun()
    if b.button(t("Suivante", "Next"), disabled=i == n - 1, key=f"{prefix}_next"):
        st.session_state[f"{prefix}_i"] = i + 1
        st.rerun()
    return answers, i == n - 1
