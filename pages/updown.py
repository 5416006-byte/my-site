import random
import streamlit as st

# Page setup
st.set_page_config(
    page_title="NEON UP & DOWN",
    page_icon="⚡",
    layout="centered",
    initial_sidebar_state="collapsed",
)

MAX_TRIES = 7


# Game state
def reset_game():
    st.session_state.answer = random.randint(1, 100)
    st.session_state.tries = 0
    st.session_state.history = []
    st.session_state.status = "playing"
    st.session_state.guess = 50


if "answer" not in st.session_state:
    reset_game()


def check_guess():
    if st.session_state.status != "playing":
        return

    guess = int(st.session_state.guess)
    answer = st.session_state.answer
    st.session_state.tries += 1

    if guess == answer:
        hint = "정답"
        st.session_state.status = "won"
    elif guess < answer:
        hint = "UP"
    else:
        hint = "DOWN"

    st.session_state.history.append((guess, hint))

    if (
        st.session_state.tries >= MAX_TRIES
        and st.session_state.status != "won"
    ):
        st.session_state.status = "lost"


# Cyberpunk mobile layout
st.markdown(
    """
    <style>
    :root {
        --bg: #070912;
        --panel: #101625;
        --cyan: #00f5ff;
        --pink: #ff2ca9;
        --yellow: #f6ff69;
        --muted: #9babca;
        --white: #f1f6ff;
    }

    .stApp {
        color: var(--white);
        background:
            radial-gradient(ellipse at top right, #311037 0%, transparent 45%),
            radial-gradient(ellipse at bottom left, #05333c 0%, transparent 45%),
            var(--bg);
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    [data-testid="stMainBlockContainer"], .main .block-container {
        max-width: 460px;
        padding: 3.5rem 1rem 2rem;
    }

    .game-heading {
        padding: 1.3rem 1rem;
        border: 1px solid #00f5ff66;
        border-left: 5px solid var(--cyan);
        background: linear-gradient(120deg, #101b2c, #171025);
        box-shadow: 0 0 22px #00f5ff12;
        border-radius: 4px;
    }

    .game-heading h1 {
        margin: 0;
        padding: 0;
        font-size: clamp(1.8rem, 7vw, 2.5rem);
        font-weight: 900;
        letter-spacing: -0.045em;
        color: var(--cyan);
        text-shadow: 0 0 15px #00f5ff44;
    }

    .game-heading p {
        margin: 0.6rem 0 0;
        font-size: 0.9rem;
        color: var(--muted);
    }

    .attempts {
        background: var(--panel);
        border: 1px solid #2b3b50;
        padding: 1rem;
        border-radius: 8px;
    }

    .attempts-top {
        display: flex;
        justify-content: space-between;
        align-items: baseline;
        color: var(--muted);
    }

    .attempts-top strong {
        color: var(--yellow);
        font-size: 1.5rem;
    }

    .life-bar {
        display: flex;
        gap: 5px;
        margin-top: 0.75rem;
    }

    .life {
        height: 7px;
        flex: 1;
        border-radius: 2px;
        background: #28364d;
    }

    .life.active {
        background: var(--cyan);
        box-shadow: 0 0 8px #00f5ff77;
    }

    .signal {
        text-align: center;
        background: #101625;
        border: 1px solid #304359;
        border-radius: 8px;
        padding: 1rem;
        min-height: 90px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        gap: 0.25rem;
    }

    .signal strong {
        font-size: 1.9rem;
        font-weight: 900;
        color: var(--white);
    }

    .signal small { color: var(--muted); }
    .signal.up strong { color: var(--cyan); }
    .signal.down strong { color: var(--pink); }
    .signal.won strong { color: var(--yellow); }
    .signal.lost strong { color: var(--pink); }

    [data-testid="stForm"] {
        border: 1px solid #314259;
        background: #101625;
        border-radius: 8px;
        padding: 0.9rem;
    }

    [data-testid="stWidgetLabel"] p {
        color: var(--white) !important;
        font-weight: 700;
    }

    [data-testid="stNumberInput"] [data-baseweb="input"] {
        background-color: #070c17 !important;
        border: 1px solid #00f5ff88 !important;
        border-radius: 5px;
    }

    [data-testid="stNumberInput"] input {
        background: #070c17 !important;
        color: var(--cyan) !important;
        text-align: center;
        font-size: 1.55rem !important;
        font-weight: 800;
        min-height: 54px;
    }

    [data-testid="stNumberInput"] button {
        background: #1b2940 !important;
        color: var(--white) !important;
        min-height: 54px;
    }

    [data-testid="stFormSubmitButton"] button {
        width: 100%;
        min-height: 52px;
        background: var(--cyan) !important;
        color: #071018 !important;
        border: 0 !important;
        border-radius: 5px;
        box-shadow: 0 0 16px #00f5ff33;
    }

    [data-testid="stFormSubmitButton"] button p {
        color: #071018 !important;
        font-size: 1.1rem;
        font-weight: 900;
    }

    [data-testid="stFormSubmitButton"] button:disabled {
        opacity: 0.45;
        box-shadow: none;
    }

    [data-testid="stButton"] button {
        width: 100%;
        min-height: 48px;
        background: #170d23 !important;
        color: var(--pink) !important;
        border: 1px solid var(--pink) !important;
        border-radius: 5px;
    }

    [data-testid="stButton"] button p {
        color: var(--pink) !important;
        font-weight: 800;
    }

    .history-title {
        color: var(--white);
        font-size: 1rem;
        font-weight: 800;
        margin: 0 0 0.65rem;
    }

    .history-row {
        display: grid;
        grid-template-columns: 1fr 1fr 1fr;
        align-items: center;
        padding: 0.75rem 0.85rem;
        margin-bottom: 5px;
        background: #111828;
        border: 1px solid #29354a;
        border-radius: 5px;
        color: var(--white);
        font-size: 0.9rem;
    }

    .history-row span:nth-child(2) { text-align: center; }
    .history-row span:last-child {
        text-align: right;
        font-weight: 800;
    }

    .history-row .up { color: var(--cyan); }
    .history-row .down { color: var(--pink); }
    .history-row .won { color: var(--yellow); }
    .history-row .muted, .empty { color: var(--muted); }

    @media (max-width: 480px) {
        [data-testid="stMainBlockContainer"], .main .block-container {
            padding: 3rem 0.85rem 1.5rem;
        }
        .game-heading { padding: 1rem 0.85rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# Game title
st.markdown(
    """
    <div class="game-heading">
        <h1>NEON UP &amp; DOWN</h1>
        <p>1~100 사이의 숫자를 7번 안에 맞혀보세요.</p>
    </div>
    """,
    unsafe_allow_html=True,
)


# Remaining attempts
remaining = MAX_TRIES - st.session_state.tries
life_bar = "".join(
    '<span class="life active"></span>'
    if i < remaining
    else '<span class="life"></span>'
    for i in range(MAX_TRIES)
)

st.markdown(
    f"""
    <div class="attempts">
        <div class="attempts-top">
            <span>남은 기회</span>
            <strong>{remaining} / {MAX_TRIES}</strong>
        </div>
        <div class="life-bar">{life_bar}</div>
    </div>
    """,
    unsafe_allow_html=True,
)


# Latest hint
status = st.session_state.status
history = st.session_state.history

if status == "won":
    signal_class = "won"
    signal_title = "정답!"
    signal_message = f"{st.session_state.tries}번 만에 맞혔습니다."
elif status == "lost":
    signal_class = "lost"
    signal_title = f"{history[-1][1]} · GAME OVER"
    signal_message = f"기회 소진! 정답은 {st.session_state.answer}입니다."
elif history:
    hint = history[-1][1]
    signal_class = hint.lower()
    signal_title = f"↑ {hint}" if hint == "UP" else f"↓ {hint}"
    signal_message = (
        "더 큰 숫자를 입력하세요."
        if hint == "UP"
        else "더 작은 숫자를 입력하세요."
    )
else:
    signal_class = ""
    signal_title = "READY"
    signal_message = "첫 번째 숫자를 입력하세요."

st.markdown(
    f"""
    <div class="signal {signal_class}">
        <strong>{signal_title}</strong>
        <small>{signal_message}</small>
    </div>
    """,
    unsafe_allow_html=True,
)


# Number input and submit
game_finished = status != "playing"

with st.form("guess_form", clear_on_submit=False):
    st.number_input(
        "숫자 입력",
        min_value=1,
        max_value=100,
        step=1,
        key="guess",
        disabled=game_finished,
    )

    st.form_submit_button(
        "확인",
        on_click=check_guess,
        use_container_width=True,
        disabled=game_finished,
        type="primary",
    )

st.button(
    "↻ 다시 하기",
    on_click=reset_game,
    use_container_width=True,
)


# Guess history
st.markdown(
    '<div class="history-title">입력 기록</div>',
    unsafe_allow_html=True,
)

if not history:
    st.markdown(
        '<p class="empty">아직 입력한 숫자가 없습니다.</p>',
        unsafe_allow_html=True,
    )
else:
    for index, (number, hint) in enumerate(history, start=1):
        hint_class = "won" if hint == "정답" else hint.lower()
        st.markdown(
            f"""
            <div class="history-row">
                <span class="muted">{index}회차</span>
                <span>{number}</span>
                <span class="{hint_class}">{hint}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
