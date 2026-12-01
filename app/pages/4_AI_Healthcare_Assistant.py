
import streamlit as st

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.ai_assistant import (
    retrieve_context,
    generate_answer
)

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="RevCycleIQ AI Assistant",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 RevCycleIQ - AI Healthcare Assistant")

st.caption(
    "Ask questions about healthcare billing, "
    "denial management, payment posting and AR follow-up."
)

st.info(
    "This assistant uses synthetic educational documents "
    "and an online AI model. It does not provide official "
    "payer policy guidance."
)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "conversation_history" not in st.session_state:
    st.session_state.conversation_history = []


# --------------------------------------------------
# CLEAR CHAT
# --------------------------------------------------

if st.button("Clear Chat"):
    st.session_state.messages = []
    st.session_state.conversation_history = []
    st.rerun()


# --------------------------------------------------
# DISPLAY CHAT HISTORY
# --------------------------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            with st.expander("View Retrieved Sources"):

                for source in message.get("sources", []):

                    st.markdown(
                        f"**Source {source['number']}**"
                    )

                    st.write(
                        f"Document: {source['source']}"
                    )

                    st.write(
                        f"Chunk: {source['chunk']}"
                    )

                    st.write(source["content"])

                    st.divider()


# --------------------------------------------------
# CHAT INPUT
# --------------------------------------------------

question = st.chat_input(
    "Ask a healthcare revenue cycle question..."
)


if question:

    # Display user question
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    # Generate AI response
    with st.chat_message("assistant"):

        with st.spinner("Searching knowledge base and generating answer..."):

            try:

                context, sources = retrieve_context(question)

                if not context.strip():

                    answer = (
                        "I could not find relevant information "
                        "in the knowledge base for this question."
                    )

                else:

                    answer = generate_answer(
                        question,
                        context,
                        st.session_state.conversation_history
                    )

                st.markdown(answer)

                # Display source documents
                with st.expander("View Retrieved Sources"):

                    for source in sources:

                        st.markdown(
                            f"**Source {source['number']}**"
                        )

                        st.write(
                            f"Document: {source['source']}"
                        )

                        st.write(
                            f"Chunk: {source['chunk']}"
                        )

                        st.write(source["content"])

                        st.divider()

                # Save assistant response
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })

                # Maintain conversation history
                st.session_state.conversation_history.extend([
                    {
                        "role": "user",
                        "content": question
                    },
                    {
                        "role": "assistant",
                        "content": answer
                    }
                ])

            except Exception as error:

                st.error(f"Something went wrong: {error}")
