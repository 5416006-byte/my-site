
import streamlit as st  # Streamlit 라이브러리 불러오기
from pathlib import Path  # 파일 경로 확인 기능 불러오기

# 페이지 기본 설정
st.set_page_config(
    page_title="솔의 디지털 명함",
    page_icon="🎮",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 왼쪽 사이드바 구성
with st.sidebar:
    st.header("프로필")  # 프로필 제목

    profile_path = Path(__file__).parent / "profile.png"  # 사진 경로 설정

    if profile_path.is_file():
        st.image(str(profile_path), width=200)  # 너비 200px로 사진 표시
    else:
        st.title("👤")  # 사진이 없으면 이모지 표시

    st.subheader("솔 · SOL")  # 이름 표시
    st.write("대학생")  # 신분 표시

# 본문 제목
st.title("안녕하세요솔입니다잘부탁드립니다")
st.write("컨텐츠서퍼 지망생 / 취준생(진) ")
st.divider()

# 본문을 2:1 비율의 두 열로 나누기
col1, col2 = st.columns([2, 1])

# 왼쪽 본문 영역
with col1:
    st.subheader("🙋 자기소개")
    st.write("유튜브 스크린타임 12시간. 게임하기를 좋아하는 대학생입니다.")

    st.subheader("내가 좋아하는 영상")
    st.video("https://www.youtube.com/watch?v=NS7tSrMrWsc")

    st.link_button(
        "유튜브 채널 구경가기",
        "https://www.youtube.com/@helloiamwoninicetomeetyou"
    )

# 오른쪽 본문 영역
with col2:
    st.subheader("💬 나의 슬로건")
    st.info("취미는 잠자기, 특기는 누워있기")

    st.subheader("🧩 MBTI")
    st.write("**ISFP**")

    st.subheader("🎮 나의 취미")
    st.markdown("- 영상미디어 탐구")
    st.markdown("- 롤 플레잉 콘텐츠 체험")
    st.markdown("- 디지털 그래픽 생성")

    st.link_button(
        "인스타그램 구경가기",
        "https://www.instagram.com/onjmmk_925/"
    )

# 페이지 하단
st.divider()
st.caption("AI와 함께 만든 나의 디지털 명함입니다.")
