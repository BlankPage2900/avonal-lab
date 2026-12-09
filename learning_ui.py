"""Frank's chat modes and course navigation inside Beginner Friendly."""

import logging
import sqlite3

import streamlit as st

from learning_curriculum import CHAPTERS, COURSE_TITLE
from learning_files import (
    FILE_TYPES, attachment_label, graph_output_folder, graph_path,
    list_attachments, read_attachment, save_attachment,
)
from learning_memory import is_complete, read_progress, record_understanding, select_chapter
from learning_teacher import assess_topic, learning_func


def _conversation_sidebar(user_id: str) -> None:
    archived = st.session_state.setdefault(f"frank_conversations_{user_id}", [])
    if st.sidebar.button("New Conversation", key="frank_new_conversation"):
        if st.session_state.messages:
            archived.append(st.session_state.messages)
        st.session_state.messages = []
        st.rerun()
    with st.sidebar.expander("Conversations"):
        if not archived:
            st.caption("Past conversations from this session will appear here.")
        for index, messages in enumerate(archived):
            title = next((message["content"] for message in messages if message["role"] == "user"), "Conversation")
            if st.button(f"{index + 1}. {title[:45]}", key=f"frank_open_conversation_{index}"):
                previous = archived.pop(index)
                if st.session_state.messages:
                    archived.append(st.session_state.messages)
                st.session_state.messages = previous
                st.rerun()


def _magazine() -> None:
    from blankpage_shared.published_content import get_learning_fun_facts, get_learning_magazines

    with st.sidebar.expander("Fun Fact Magazine"):
        try:
            facts = get_learning_fun_facts(limit=5)
            magazines = get_learning_magazines(limit=5)
        except (OSError, sqlite3.Error):
            st.caption("Published articles are temporarily unavailable.")
            return
        if not facts and not magazines:
            st.caption("No published articles yet.")
        for article in magazines:
            st.markdown(f"**{article['title']}**")
            for block in article["content"]:
                st.write(block["text"])
        for fact in facts:
            st.markdown(f"**{fact['title']}**")
            st.write(fact["content"])
            st.caption(fact["source"])


def _course_sidebar(user_id: str, account_path, chapter: str, positions: dict) -> None:
    with st.sidebar.expander(COURSE_TITLE, expanded=True):
        unlocked = is_complete("prologue", positions)
        for chapter_id, (title, _, _) in CHAPTERS.items():
            locked = chapter_id != "prologue" and not unlocked
            status = " · 未解锁" if locked else " · 已完成" if is_complete(chapter_id, positions) else ""
            if st.button(title + status, key=f"frank_chapter_{chapter_id}", disabled=locked,
                         type="primary" if chapter == chapter_id else "secondary", width="stretch"):
                select_chapter(account_path, user_id, chapter_id)
                st.rerun()


def _file_sidebar(user_id: str, account_path) -> str | None:
    key = f"frank_attachment_{user_id}"
    if st.session_state.pop(f"{key}_clear", False):
        st.session_state.pop(key, None)
    with st.sidebar.expander("My Files"):
        st.caption("Learning files stay in Beginner Friendly. A selected file is sent to Gemini with your next message.")
        generation = st.session_state.get(f"{key}_upload_generation", 0)
        upload = st.file_uploader("Upload learning file", type=sorted(FILE_TYPES),
                                  key=f"{key}_upload_{generation}")
        if st.button("Save learning file", key=f"{key}_save", disabled=upload is None):
            try:
                save_attachment(account_path, user_id, upload.name, upload.getvalue())
            except (ValueError, OSError) as error:
                st.error(str(error) if isinstance(error, ValueError) else "The file could not be saved.")
            else:
                st.session_state[f"{key}_upload_generation"] = generation + 1
                st.rerun()
        files = list_attachments(account_path, user_id)
        return st.selectbox("Attach saved learning file", files, index=None,
                            format_func=lambda item: f"{attachment_label(item)} ({item[:6]})", key=key)


def _first_lesson_turn(user_id: str, account_path, chapter: str, topic: int, messages: list) -> None:
    attempt = f"frank_lesson_attempt_{user_id}_{chapter}_{topic}"
    if st.session_state.get(attempt) and not st.button("Retry lesson", key=f"{attempt}_retry"):
        st.info("Frank couldn't open the lesson. You can retry or ask a question below.")
        return
    try:
        with st.spinner("Frank is preparing your lesson…"):
            result = learning_func("Begin teaching the current topic now.", chapter=chapter, topic_index=topic,
                                   graph_output_dir=graph_output_folder(account_path, user_id))
    except Exception as error:
        logging.getLogger(__name__).warning("Lesson start failed (%s)", type(error).__name__)
        st.session_state[attempt] = True
        st.warning("Frank couldn't open the lesson. Your progress is saved.")
    else:
        messages.append({"role": "assistant", "content": result["explanation"], "topic": topic,
                         "graphs": result.get("graphs", [])})
        st.session_state.pop(attempt, None)


def render_frank(user_id: str, account_path, render_message) -> None:
    mode = st.sidebar.radio("Frank mode", ("Conversation Mode", "Learning Mode"), key=f"frank_mode_{user_id}")
    lesson = mode == "Learning Mode"
    chapter, topic = None, 0
    if lesson:
        chapter, positions = read_progress(account_path, user_id)
        topic = positions.get(chapter, 0)
        _course_sidebar(user_id, account_path, chapter, positions)
        st.subheader(CHAPTERS[chapter][0])
        if is_complete(chapter, positions):
            st.success("本章已完成。你可以继续提问，或从侧栏选择开放章节。")
        else:
            st.caption(CHAPTERS[chapter][2][topic])
        messages = st.session_state.setdefault(f"frank_lesson_{user_id}_{chapter}", [])
        has_topic = any(item["role"] == "assistant" and item.get("topic") == topic for item in messages)
        if not has_topic and not is_complete(chapter, positions):
            _first_lesson_turn(user_id, account_path, chapter, topic, messages)
    else:
        _conversation_sidebar(user_id)
        messages = st.session_state.messages
        if not messages:
            st.caption("Ask Frank a question about semiconductors.")
    _magazine()
    attachment_id = _file_sidebar(user_id, account_path)

    for index, message in enumerate(messages):
        render_message(message, index)
        for artifact in message.get("graphs", []):
            path = graph_path(account_path, user_id, artifact)
            if path.is_file():
                st.image(str(path), width="stretch")

    with st.container(key="message_composer"):
        with st.form("message_form", clear_on_submit=True):
            entry, send = st.columns([7, 1], vertical_alignment="center")
            prompt = entry.text_input("Message", placeholder="Ask Frank something…", label_visibility="collapsed")
            submitted = send.form_submit_button("Send", width="stretch")
    if not submitted:
        return
    if not prompt.strip():
        st.warning("Please type a message before sending.")
        return
    attachment = None
    if attachment_id:
        try:
            attachment = read_attachment(account_path, user_id, attachment_id)
        except (OSError, ValueError):
            st.error("The selected attachment could not be read. Choose another file.")
            return
    _answer(user_id, account_path, chapter, topic, messages, prompt.strip(), attachment)


def _answer(user_id, account_path, chapter, topic, messages, prompt, attachment) -> None:
    teacher_turn = next((item["content"] for item in reversed(messages)
                         if item["role"] == "assistant" and item.get("topic") == topic), None)
    advance = False
    with st.spinner("Frank is thinking…"):
        if chapter and teacher_turn and topic < len(CHAPTERS[chapter][2]):
            try:
                advance = assess_topic(chapter, topic, teacher_turn, prompt)
            except Exception as error:
                logging.getLogger(__name__).warning("Understanding check failed (%s)", type(error).__name__)
        try:
            next_topic = topic + int(advance)
            reply = learning_func(prompt, conversation_history=messages, chapter=chapter,
                                  topic_index=next_topic, attachment=attachment,
                                  graph_output_dir=graph_output_folder(account_path, user_id))
        except Exception as error:
            logging.getLogger(__name__).warning("Frank reply failed (%s)", type(error).__name__)
            st.error("Frank couldn't reply. Try again. Your progress hasn't changed.")
            return
    if advance and not record_understanding(account_path, user_id, chapter, topic):
        st.warning("Progress changed in another session. Reopen the current lesson before continuing.")
        return
    display_prompt = prompt
    if attachment:
        display_prompt += f"\n\nAttachment: {attachment['name']}"
        st.session_state[f"frank_attachment_{user_id}_clear"] = True
    messages.extend([{"role": "user", "content": display_prompt},
                     {"role": "assistant", "content": reply["explanation"], "topic": next_topic,
                      "graphs": reply.get("graphs", [])}])
    st.rerun()
