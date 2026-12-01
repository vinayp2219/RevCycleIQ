import sys
from pathlib import Path

import streamlit as st

# Add project root to Python path
PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.data_assistant import ask_data_assistant


st.set_page_config(
    page_title="AI Data Analytics | RevCycleIQ",
    page_icon="📊",
    layout="wide"
)

st.title("📊 AI Data Analytics")
st.write(
    "Ask questions about claims, denials, payers, and outstanding AR "
    "using natural language."
)

st.info(
    "This assistant uses predefined SQL analytics queries and AI-generated "
    "explanations. All project data is synthetic and educational."
)

# Initialize chat history
if "analytics_messages" not in st.session_state:
    st.session_state.analytics_messages = []

# Clear conversation
if st.button("Clear Chat"):
    st.session_state.analytics_messages = []
    st.rerun()

# Display previous messages
for message in st.session_state.analytics_messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message["role"] == "assistant" and message.get("data") is not None:
            with st.expander("View Database Results"):
                st.dataframe(
                    message["data"],
                    use_container_width=True
                )

# Chat input
question = st.chat_input(
    "Ask something about your healthcare claims data..."
)

if question:

    # Display user question
    st.session_state.analytics_messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    # Generate answer
    with st.chat_message("assistant"):

        with st.spinner("Analyzing database and generating answer..."):

            try:
                answer, data = ask_data_assistant(question)

                st.markdown(answer)

                with st.expander("View Database Results"):
                    st.dataframe(
                        data,
                        use_container_width=True
                    )

                st.session_state.analytics_messages.append({
                    "role": "assistant",
                    "content": answer,
                    "data": data
                })

            except Exception as e:
                st.error(f"Something went wrong: {e}")