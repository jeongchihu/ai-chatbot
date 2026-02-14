import streamlit as st
import google.generativeai as genai

# 1. 페이지 설정
st.set_page_config(page_title="지식 통합 AI", page_icon="🎓", layout="wide")

# [디자인] 빨간색 네모 중단 버튼을 위한 CSS 스타일링
st.markdown("""
    <style>
    /* 중단 버튼: 빨간 네모 디자인 */
    div[data-testid="column"] button:has(div:contains("■")) {
        background-color: #FF0000 !important;
        color: white !important;
        border: none !important;
        width: 42px !important;
        height: 42px !important;
        display: flex;
        justify-content: center;
        align-items: center;
    }
    /* 사이드바 및 버튼 레이아웃 최적화 */
    section[data-testid="stSidebar"] .stButton button {
        border-radius: 5px;
    }
    </style>
    """, unsafe_allow_html=True)

# 2. API 및 고지능 모델 설정 (gemini-2.5-flash 고정)
try:
    genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
    # [지능 업그레이드] 성인 대상의 전문적이고 논리적인 페르소나
    model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        system_instruction=(
            "너는 대학 교수이자 각 분야 최고의 전문가야. "
            "사용자는 성인이며, 너는 매우 논리적이고 깊이 있는 분석을 제공해야 해. "
            "간결하면서도 통찰력 있는 답변을 제공하고, 전문 용어를 적절히 섞어 지적인 대화를 주도해줘."
        )
    )
except Exception as e:
    st.error(f"연결 오류: {e}")
    st.stop()

# 3. 세션 상태 초기화
if "chat_sessions" not in st.session_state:
    st.session_state.chat_sessions = []
if "messages" not in st.session_state:
    st.session_state.messages = []
if "is_responding" not in st.session_state:
    st.session_state.is_responding = False

# 4. 사이드바 - 대화 관리
with st.sidebar:
    st.title("🎓 아카이브")
    
    # 새 채팅 버튼
    if st.button("➕ 새 대화 시작", use_container_width=True):
        if st.session_state.messages:
            # 현재 대화를 기록에 추가 (첫 메시지를 제목으로)
            title = st.session_state.messages[0]["content"][:12] + "..."
            st.session_state.chat_sessions.insert(0, {"title": title, "history": st.session_state.messages})
            st.session_state.messages = []
            st.rerun()

    st.divider()
    st.subheader("이전 채팅 목록")
    
    # 개별 삭제 기능이 포함된 대화 목록
    for idx, session in enumerate(st.session_state.chat_sessions):
        col1, col2 = st.columns([0.75, 0.25])
        with col1:
            if st.button(f"📖 {session['title']}", key=f"load_{idx}", use_container_width=True):
                st.session_state.messages = session['history']
                st.rerun()
        with col2:
            # [요구사항] "이 채팅 기록 삭제" 툴팁 휴지통 버튼
            if st.button("🗑️", key=f"del_{idx}", help="이 채팅 기록 삭제"):
                st.session_state.chat_sessions.pop(idx)
                st.rerun()

# 5. 메인 채팅 레이아웃
st.title("🎓 지식 통합 AI")
st.caption("Expert Analysis Mode: gemini-2.5-flash")

# 메시지 출력 루프
for i, msg in enumerate(st.session_state.messages):
    with st.chat_message(msg["role"]):
        if msg["role"] == "user" and i == len(st.session_state.messages) - 1 and st.session_state.is_responding:
            # 질문 우측에 빨간 네모 중단 버튼 배치
            col_txt, col_btn = st.columns([0.93, 0.07])
            col_txt.write(msg["content"])
            if col_btn.button("■", help="생성 중단"):
                st.session_state.is_responding = False
                st.stop()
        else:
            st.write(msg["content"])

# 6. 채팅 입력 및 응답 생성 로직
if prompt := st.chat_input("대화를 시작해 보세요..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.session_state.is_responding = True
    st.rerun()

if st.session_state.is_responding:
    with st.chat_message("assistant", avatar="🎓"):
        try:
            # 고성능 답변 생성
            response = model.generate_content(st.session_state.messages[-1]["content"])
            full_response = response.text
            
            st.write(full_response)
            st.session_state.messages.append({"role": "assistant", "content": full_response})
            st.session_state.is_responding = False
            st.rerun()
        except Exception as e:
            st.error(f"응답 생성 중 오류: {e}")
            st.session_state.is_responding = False