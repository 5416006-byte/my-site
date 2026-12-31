# -*- coding: utf-8 -*-
import streamlit as st
from pathlib import Path

# app.py가 있는 폴더를 기준으로 파일 찾기
BASE_DIR = Path(__file__).parent.resolve()

st.set_page_config(
    page_title="반가워! 나는 솔이야",
    page_icon="👋",
    layout="wide",
)

# 기존 프로필 사이드바
with st.sidebar:
    profile_path = BASE_DIR / "profile.png"

    if profile_path.is_file():
        st.image(str(profile_path), width=200)
    else:
        st.title("👤")

    st.header("솔 · SOL")
    st.caption("대학생")

# 기존 디지털 명함 본문
st.title("반가워! 나는 솔이야 👋")
st.write("제 디지털 명함에 오신 것을 환영합니다!")
st.divider()

left, right = st.columns([2, 1])

with left:
    st.subheader("자기소개")
    st.write(
        "안녕하세요. 솔입니다. 잘 부탁드립니다. "
        "취미로 게임하기를 좋아하는 대학생입니다."
    )

    st.subheader("내가 좋아하는 영상")
    st.video("https://www.youtube.com/watch?v=NS7tSrMrWsc")

    st.link_button(
        "유튜브 채널 구경가기",
        "https://www.youtube.com/@helloiamwoninicetomeetyou",
    )

with right:
    st.subheader("슬로건")
    st.write("취미는 잠자기, 특기는 누워있기")

    st.subheader("MBTI")
    st.write("ISFP")

    st.subheader("취미")
    st.markdown(
        "- 영상미디어 탐구\n"
        "- 롤 플레잉 콘텐츠 체험\n"
        "- 디지털 그래픽 생성"
    )

    st.link_button(
        "인스타그램 구경가기",
        "https://www.instagram.com/onjmmk_925/",
    )

# 추가 1: 내가 만든 앱 (한 줄에 카드 3개)
st.divider()
st.subheader("내가 만든 앱")

apps = [
    (
        "pages/menu.py",
        "디너 셀렉트",
        "오늘의 저녁 메뉴를 선택하세요.",
    ),
    (
        "pages/updown.py",
        "네온 업&다운",
        "7번 안에 숫자를 맞혀 보세요.",
    ),
    (
        "pages/my_app.py",
        "스타레일 추천덱",
        "함께 항해하는 플레이어를 선택하고, 나만의 4인파티를 찾아보세요.",
    ),
]

app_columns = st.columns(3)

for column, (relative_path, title, description) in zip(app_columns, apps):
    with column:
        with st.container(border=True):
            st.subheader(title)
            st.write(description)

            # 실제 파일이 존재할 때만 페이지 링크 표시
            page_path = BASE_DIR / relative_path

            if page_path.is_file():
                try:
                    # pages 폴더의 링크는 app.py 기준 상대 경로 사용
                    st.page_link(relative_path, label="앱 열기")
                except Exception:
                    st.info(
                        "앱 페이지를 연결할 수 없습니다. "
                        "pages 폴더와 파일 이름을 확인해 주세요."
                    )
            else:
                st.info(f"{relative_path} 파일이 없습니다.")

# 추가 2: 내가 만든 영상
st.divider()
st.subheader("내가 만든 영상")

video_path = BASE_DIR / "my_video.mp4"

if video_path.is_file():
    try:
        st.video(str(video_path))
    except Exception:
        st.info("영상을 불러올 수 없습니다. MP4 파일을 확인해 주세요.")
else:
    st.info("my_video.mp4 파일을 app.py와 같은 폴더에 넣어 주세요.")

st.caption("AI(Google Flow)로 만든 영상입니다.")
