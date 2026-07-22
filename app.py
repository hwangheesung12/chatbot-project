import os

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

from database import (
    add_message,
    clear_messages,
    create_chat_room,
    delete_chat_room,
    get_chat_room,
    get_chat_rooms,
    get_messages,
    init_db,
)


# --------------------------------------------------
# 기본 설정
# --------------------------------------------------

load_dotenv()
init_db()

st.set_page_config(
    page_title="AI 챗봇",
    page_icon="🤖",
    layout="centered",
)

st.title("🤖 Streamlit AI 챗봇")
st.caption("OpenAI API와 SQLite를 활용한 다중 채팅방 챗봇")


# --------------------------------------------------
# Session State 초기화
# --------------------------------------------------

if "selected_room_id" not in st.session_state:
    st.session_state.selected_room_id = None

if "confirm_delete_room" not in st.session_state:
    st.session_state.confirm_delete_room = False

if "confirm_clear_messages" not in st.session_state:
    st.session_state.confirm_clear_messages = False


# --------------------------------------------------
# OpenAI 클라이언트 생성
# --------------------------------------------------

api_key = os.getenv("OPENAI_API_KEY")

client = None

if api_key:
    client = OpenAI(api_key=api_key)


# --------------------------------------------------
# 채팅방 목록 정리 함수
# --------------------------------------------------

def sync_selected_room():
    """
    선택된 채팅방이 없거나 삭제된 경우
    첫 번째 채팅방을 자동으로 선택한다.
    """
    rooms = get_chat_rooms()
    room_ids = [room["room_id"] for room in rooms]

    if not rooms:
        st.session_state.selected_room_id = None
        return

    if st.session_state.selected_room_id not in room_ids:
        st.session_state.selected_room_id = rooms[0]["room_id"]


def generate_ai_response(messages):
    """
    현재 채팅방의 전체 대화를 OpenAI API에 전달하고
    AI 답변 문자열을 반환한다.
    """
    if client is None:
        raise RuntimeError(
            "OPENAI_API_KEY를 찾을 수 없습니다. "
            ".env 파일에 API 키를 등록해 주세요."
        )

    input_messages = [
        {
            "role": "system",
            "content": (
                "당신은 친절하고 정확하게 답변하는 AI 도우미입니다. "
                "사용자의 질문에 이해하기 쉽게 답변하세요."
            ),
        }
    ]

    for message in messages:
        input_messages.append(
            {
                "role": message["role"],
                "content": message["content"],
            }
        )

    response = client.responses.create(
        model="gpt-4.1-mini",
        input=input_messages,
    )

    return response.output_text


sync_selected_room()


# --------------------------------------------------
# 사이드바
# --------------------------------------------------

with st.sidebar:
    st.header("💬 채팅방 관리")

    with st.form("create_room_form", clear_on_submit=True):
        new_room_name = st.text_input(
            "새 채팅방 이름",
            placeholder="예: Python 질문방",
        )

        create_button = st.form_submit_button(
            "새 채팅방 생성",
            use_container_width=True,
        )

        if create_button:
            try:
                new_room_id = create_chat_room(new_room_name)
                st.session_state.selected_room_id = new_room_id
                st.session_state.confirm_delete_room = False
                st.session_state.confirm_clear_messages = False
                st.rerun()

            except ValueError as error:
                st.error(str(error))

            except Exception as error:
                st.error(f"채팅방 생성 중 오류가 발생했습니다: {error}")

    st.divider()

    rooms = get_chat_rooms()

    if rooms:
        room_options = {
            room["room_id"]: room["room_name"]
            for room in rooms
        }

        room_ids = list(room_options.keys())

        selected_index = 0

        if st.session_state.selected_room_id in room_ids:
            selected_index = room_ids.index(
                st.session_state.selected_room_id
            )

        selected_room_id = st.selectbox(
            "채팅방 선택",
            options=room_ids,
            index=selected_index,
            format_func=lambda room_id: room_options[room_id],
        )

        if selected_room_id != st.session_state.selected_room_id:
            st.session_state.selected_room_id = selected_room_id
            st.session_state.confirm_delete_room = False
            st.session_state.confirm_clear_messages = False
            st.rerun()

        st.divider()

        # 현재 채팅방 대화 비우기
        if not st.session_state.confirm_clear_messages:
            if st.button(
                "현재 대화 전체 비우기",
                use_container_width=True,
            ):
                st.session_state.confirm_clear_messages = True
                st.session_state.confirm_delete_room = False
                st.rerun()

        else:
            st.warning("현재 채팅방의 모든 대화를 삭제할까요?")

            clear_col1, clear_col2 = st.columns(2)

            with clear_col1:
                if st.button(
                    "비우기",
                    type="primary",
                    use_container_width=True,
                ):
                    clear_messages(
                        st.session_state.selected_room_id
                    )

                    st.session_state.confirm_clear_messages = False
                    st.rerun()

            with clear_col2:
                if st.button(
                    "취소",
                    key="cancel_clear",
                    use_container_width=True,
                ):
                    st.session_state.confirm_clear_messages = False
                    st.rerun()

        st.divider()

        # 현재 채팅방 삭제
        if not st.session_state.confirm_delete_room:
            if st.button(
                "현재 채팅방 삭제",
                type="secondary",
                use_container_width=True,
            ):
                st.session_state.confirm_delete_room = True
                st.session_state.confirm_clear_messages = False
                st.rerun()

        else:
            st.error("채팅방과 모든 대화를 삭제할까요?")

            delete_col1, delete_col2 = st.columns(2)

            with delete_col1:
                if st.button(
                    "삭제",
                    type="primary",
                    use_container_width=True,
                ):
                    delete_chat_room(
                        st.session_state.selected_room_id
                    )

                    st.session_state.selected_room_id = None
                    st.session_state.confirm_delete_room = False

                    sync_selected_room()
                    st.rerun()

            with delete_col2:
                if st.button(
                    "취소",
                    key="cancel_delete",
                    use_container_width=True,
                ):
                    st.session_state.confirm_delete_room = False
                    st.rerun()

    else:
        st.info("생성된 채팅방이 없습니다.")

    st.divider()

    if api_key:
        st.success("OpenAI API 키가 등록되어 있습니다.")
    else:
        st.error("OPENAI_API_KEY가 등록되지 않았습니다.")


# --------------------------------------------------
# 메인 채팅 화면
# --------------------------------------------------

selected_room_id = st.session_state.selected_room_id

if selected_room_id is None:
    st.info(
        "왼쪽 사이드바에서 새로운 채팅방을 생성해 주세요."
    )
    st.stop()


current_room = get_chat_room(selected_room_id)

if current_room is None:
    st.error("선택한 채팅방을 찾을 수 없습니다.")
    st.session_state.selected_room_id = None
    st.stop()


st.subheader(f"📁 {current_room['room_name']}")

messages = get_messages(selected_room_id)


# DB에 저장된 메시지 출력
for message in messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# 사용자 입력
user_input = st.chat_input("메시지를 입력하세요.")


if user_input:
    try:
        # 1. 사용자 메시지를 먼저 DB에 저장
        add_message(
            room_id=selected_room_id,
            role="user",
            content=user_input,
        )

        # 2. 사용자 메시지가 포함된 전체 대화 다시 조회
        updated_messages = get_messages(selected_room_id)

        # 3. OpenAI API 호출
        with st.spinner("AI가 답변을 생성하고 있습니다..."):
            ai_response = generate_ai_response(updated_messages)

        # 4. AI 답변을 DB에 저장
        add_message(
            room_id=selected_room_id,
            role="assistant",
            content=ai_response,
        )

        # 5. DB 내용을 화면에 다시 표시
        st.rerun()

    except RuntimeError as error:
        st.error(str(error))

    except Exception as error:
        st.error(
            "AI 답변 생성 중 오류가 발생했습니다.\n\n"
            f"오류 내용: {error}"
        )