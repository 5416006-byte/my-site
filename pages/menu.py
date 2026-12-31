import json
import random
from datetime import datetime
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

import streamlit as st


# 페이지 기본 설정
st.set_page_config(
    page_title="저녁 뭐 먹지",
    page_icon="🍽️",
    layout="wide"
)

# 기존 블랙 앤 화이트 디자인
st.markdown("""
<style>

    .stApp {
        background-color: #121212;
        color: #F2F2F2;
    }
    [data-testid="stHeader"] {
        background-color: #121212;
    }
    .block-container {
        max-width: 1100px;
        padding-top: 3rem;
        padding-bottom: 3rem;
    }
    h1, h2, h3, p, label {
        color: #F2F2F2 !important;
    }
    [data-testid="stMetricValue"] {
        color: #FFFFFF;
    }
    [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #1C1C1C;
        border-radius: 16px;
    }
    .stButton > button,
    .stLinkButton > a,
    .stFormSubmitButton > button {
        background-color: #EDEDED !important;
        color: #121212 !important;
        border: none !important;
        border-radius: 8px;
        font-weight: 600;
        min-height: 45px;
    }
    .stButton > button:hover,
    .stLinkButton > a:hover,
    .stFormSubmitButton > button:hover {
        background-color: #BFBFBF !important;
        color: #121212 !important;
    }
    [data-baseweb="input"],
    [data-baseweb="select"] > div {
        background-color: #242424 !important;
        color: #FFFFFF !important;
    }
    [data-baseweb="tab-list"] {
        gap: 24px;
    }
    [data-baseweb="tab"] {
        color: #BFBFBF !important;
    }
    [aria-selected="true"] {
        color: #FFFFFF !important;
    }
    [data-baseweb="tab-highlight"] {
        background-color: #FFFFFF !important;
    }
    [data-testid="stImage"] img {
        border-radius: 12px;
        object-fit: cover;
        max-height: 360px;
    }
    hr {
        border-color: #333333;
    }
/* 뽑기 버튼 스타일 */
.st-key-draw_menu button {
    background-color: #FFFFFF !important;
    color: #000000 !important;
    min-height: 60px;
}

.st-key-draw_menu button p {
    color: #000000 !important;
    font-size: 22px !important;
    font-weight: 700 !important;
}</style>
""", unsafe_allow_html=True)


# 기본 메뉴 및 예시 가격
DEFAULT_MENUS = {
    "한식": {
        "순두부찌개": 9000,
        "김치찌개": 9000,
        "비빔밥": 9500,
        "제육볶음": 10000,
        "불고기": 13000
    },
    "중식": {
        "마라탕": 12000,
        "짜장면": 8000,
        "짬뽕": 10000,
        "탕수육": 18000,
        "볶음밥": 9000
    },
    "양식": {
        "파스타": 15000,
        "햄버거": 8000,
        "스테이크": 25000,
        "피자": 18000,
        "리조또": 14000,
        "샌드위치": 7500
    },
    "분식": {
        "떡볶이": 5000,
        "김밥": 4000,
        "순대": 5000,
        "라면": 4500,
        "어묵": 3500
    }
}

# 한글 문서에서 이미지를 찾지 못했을 때 사용할 영문 문서명
ENGLISH_TITLES = {
    "순두부찌개": "Sundubu-jjigae",
    "김치찌개": "Kimchi-jjigae",
    "비빔밥": "Bibimbap",
    "제육볶음": "Jeyuk-bokkeum",
    "불고기": "Bulgogi",
    "마라탕": "Malatang",
    "짜장면": "Jajangmyeon",
    "짬뽕": "Jjamppong",
    "탕수육": "Tangsuyuk",
    "볶음밥": "Fried rice",
    "파스타": "Pasta",
    "햄버거": "Hamburger",
    "스테이크": "Steak",
    "피자": "Pizza",
    "리조또": "Risotto",
    "샌드위치": "Sandwich",
    "떡볶이": "Tteokbokki",
    "김밥": "Gimbap",
    "순대": "Sundae (sausage)",
    "라면": "Ramyeon",
    "어묵": "Eomuk"
}


# 위키백과의 공개 API로 음식 대표 이미지 불러오기
# 별도의 라이브러리 설치와 API 키가 필요하지 않음
@st.cache_data(ttl=3600, show_spinner=False)
def get_food_image(menu):
    searches = [("ko", menu)]

    if menu in ENGLISH_TITLES:
        searches.append(("en", ENGLISH_TITLES[menu]))

    headers = {
        "User-Agent": "DinnerSelect/1.0 (Streamlit food recommendation app)"
    }

    for language, title in searches:
        try:
            params = urlencode({
                "action": "query",
                "titles": title,
                "prop": "pageimages",
                "piprop": "thumbnail|name",
                "pithumbsize": 900,
                "pilicense": "free",
                "redirects": 1,
                "format": "json",
                "formatversion": 2
            })

            api_url = f"https://{language}.wikipedia.org/w/api.php?{params}"
            request = Request(api_url, headers=headers)

            with urlopen(request, timeout=5) as response:
                data = json.loads(response.read())

            pages = data.get("query", {}).get("pages", [])

            if not pages:
                continue

            page = pages[0]
            image_url = page.get("thumbnail", {}).get("source")

            if not image_url:
                continue

            # URL에서 이미지 데이터를 가져와 실제로 열리는지 확인
            image_request = Request(image_url, headers=headers)

            with urlopen(image_request, timeout=5) as response:
                if not response.headers.get_content_type().startswith("image/"):
                    continue

                image_data = response.read(10 * 1024 * 1024 + 1)

            if not image_data or len(image_data) > 10 * 1024 * 1024:
                continue

            # 이미지 파일의 출처 및 라이선스 확인 링크
            file_name = page.get("pageimage")
            if file_name:
                source_url = (
                    f"https://{language}.wikipedia.org/wiki/File:"
                    + quote(file_name.replace(" ", "_"), safe="")
                )
            else:
                source_url = (
                    f"https://{language}.wikipedia.org/wiki/"
                    + quote(page["title"].replace(" ", "_"), safe="")
                )

            return image_data, source_url

        except (OSError, ValueError, KeyError):
            continue

    return None, None


# 세션 상태 초기화
if "menus" not in st.session_state:
    st.session_state.menus = {}

# 기존 사용자 메뉴와 가격은 덮어쓰지 않고 기본 메뉴를 추가
for food_category, items in DEFAULT_MENUS.items():
    saved_items = st.session_state.menus.setdefault(food_category, {})
    for food_name, food_price in items.items():
        saved_items.setdefault(food_name, food_price)

if "selected_menu" not in st.session_state:
    st.session_state.selected_menu = None

if "selected_price" not in st.session_state:
    st.session_state.selected_price = None

if "history" not in st.session_state:
    st.session_state.history = []

if "custom_images" not in st.session_state:
    st.session_state.custom_images = {}


# 앱 제목
st.title("DINNER SELECT")
st.write("오늘의 저녁 메뉴를 선택하세요.")
st.divider()

tab1, tab2, tab3 = st.tabs([
    "메뉴 뽑기",
    "메뉴 관리",
    "추첨 기록"
])


# ----------------------------
# 첫 번째 탭: 메뉴 추천
# ----------------------------
with tab1:
    left, right = st.columns([1, 1.5], gap="large")

    with left:
        st.subheader("추천 조건")

        category = st.selectbox(
            "음식 종류",
            ["전체"] + list(DEFAULT_MENUS.keys())
        )

        budget = st.number_input(
            "식사 예산 (원)",
            min_value=0,
            value=15000,
            step=1000
        )

        if category == "전체":
            candidates = {
                menu: price
                for items in st.session_state.menus.values()
                for menu, price in items.items()
            }
        else:
            candidates = st.session_state.menus[category].copy()

        candidates = {
            menu: price
            for menu, price in candidates.items()
            if price <= budget
        }

        st.metric("추천 가능 메뉴", f"{len(candidates)}개")

        if not candidates:
            st.warning(
                "예산에 맞는 메뉴가 없습니다. "
                "예산이나 음식 종류를 변경해 주세요."
            )

        if st.button(
            "뽑기",
                key="draw_menu",
                 use_container_width=True,
                disabled=not candidates
        ):
            if len(candidates) > 1:
                candidates.pop(st.session_state.selected_menu, None)

            menu = random.choice(list(candidates.keys()))
            price = candidates[menu]

            st.session_state.selected_menu = menu
            st.session_state.selected_price = price

            st.session_state.history.append({
                "시간": datetime.now().strftime("%H:%M:%S"),
                "메뉴": menu,
                "가격": f"{price:,}원",
                "예산": f"{budget:,}원"
            })

            st.balloons()

    with right:
        st.subheader("오늘의 추천")

        with st.container(border=True):
            if st.session_state.selected_menu is not None:
                menu = st.session_state.selected_menu
                price = st.session_state.selected_price

                st.title(menu)
                st.subheader(f"{price:,}원")

                # 직접 등록한 사진이 있으면 우선 표시하고,
                # 없으면 위키백과에서 대표 이미지를 자동으로 불러옴
                custom_image = st.session_state.custom_images.get(menu)

                if custom_image:
                    try:
                        st.image(
                            custom_image,
                            caption=menu,
                            use_container_width=True
                        )
                    except Exception:
                        st.info("등록한 이미지를 표시할 수 없습니다.")
                else:
                    with st.spinner("음식 이미지 불러오는 중..."):
                        image_data, source_url = get_food_image(menu)

                    if image_data:
                        try:
                            st.image(
                                image_data,
                                use_container_width=True
                            )
                            st.caption(
                                f"대표 이미지 · [출처 및 라이선스]({source_url})"
                            )
                        except Exception:
                            st.info("대표 이미지를 표시할 수 없습니다.")
                    else:
                        st.info(
                            "대표 이미지를 찾을 수 없습니다. "
                            "메뉴 추천과 지도 검색은 계속 이용할 수 있습니다."
                        )

                if price > budget:
                    st.warning("이전 추천 메뉴가 현재 예산을 초과합니다.")
                elif (
                    category != "전체"
                    and menu not in st.session_state.menus[category]
                ):
                    st.info("이전 음식 종류에서 추천받은 메뉴입니다.")
                else:
                    st.metric("남는 예산", f"{budget - price:,}원")

                st.divider()

                map_url = (
                    "https://map.naver.com/p/search/"
                    + quote(menu)
                )

                st.link_button(
                    "📍 네이버 지도에서 찾기",
                    map_url,
                    use_container_width=True
                )

            else:
                st.header("아직 선택된 메뉴가 없습니다.")
                st.write("왼쪽에서 조건을 설정하고 메뉴를 뽑아보세요.")


# ----------------------------
# 두 번째 탭: 메뉴 관리
# ----------------------------
with tab2:
    left, right = st.columns(2, gap="large")

    with left:
        st.subheader("추천 가능 메뉴")

        for food_category, items in st.session_state.menus.items():
            with st.expander(food_category, expanded=True):
                for menu, price in items.items():
                    st.write(f"{menu} — {price:,}원")

    with right:
        st.subheader("새로운 메뉴 추가")

        with st.form("add_menu_form"):
            new_category = st.selectbox(
                "음식 종류",
                list(DEFAULT_MENUS.keys())
            )

            new_menu = st.text_input("메뉴 이름")

            new_price = st.number_input(
                "메뉴 가격 (원)",
                min_value=0,
                value=10000,
                step=500
            )

            # 선택 사항: 직접 등록한 이미지를 추천 결과에 표시
            new_image = st.file_uploader(
                "메뉴 이미지 (선택)",
                type=["jpg", "jpeg", "png", "webp"]
            )

            submitted = st.form_submit_button(
                "메뉴 추가",
                use_container_width=True
            )

            if submitted:
                new_menu = new_menu.strip()

                if not new_menu:
                    st.warning("메뉴 이름을 입력해 주세요.")

                elif any(
                    new_menu in items
                    for items in st.session_state.menus.values()
                ):
                    st.warning("이미 등록된 메뉴입니다.")

                else:
                    st.session_state.menus[new_category][new_menu] = new_price

                    if new_image is not None:
                        st.session_state.custom_images[new_menu] = (
                            new_image.getvalue()
                        )

                    st.rerun()


# ----------------------------
# 세 번째 탭: 추첨 기록
# ----------------------------
with tab3:
    st.subheader("추첨 기록")

    st.metric(
        "총 추첨 횟수",
        f"{len(st.session_state.history)}회"
    )

    if st.session_state.history:
        st.dataframe(
            list(reversed(st.session_state.history)),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("아직 추첨 기록이 없습니다.")

    if st.button("추첨 기록 초기화"):
        st.session_state.history = []
        st.rerun()
