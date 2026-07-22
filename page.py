import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI


load_dotenv(override=True)


client = OpenAI()

st.title("My Chatbot")

if "messages" not in st.session_state:
    st.session_state.messages = []


for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])


def stream_ai_response(messages):
    with client.responses.stream(
        model="gpt-4.1",
        input=messages,
    ) as stream:
        for event in stream:
            if event.type == "response.output_text.delta":
                yield event.delta


prompt = st.chat_input("무엇이든 물어보세요.")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        with st.spinner("답변을 생성하고 있어요..."):
            answer = st.write_stream(
                stream_ai_response(st.session_state.messages)
            )

    st.session_state.messages.append({"role": "assistant", "content": answer})
