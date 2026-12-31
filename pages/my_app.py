# -*- coding: utf-8 -*-
"""
스타레일 추천덱 — Streamlit 입문용 팬메이드 파티 추천 앱
실행 방법: streamlit run my_app.py
필요 패키지: streamlit (나머지는 파이썬 표준 라이브러리)
"""

import streamlit as st
from itertools import combinations
from html import escape

# 1. 페이지 설정 -----------------------------------------------------------
st.set_page_config(
    page_title="스타레일 추천덱",
    page_icon="🌌",
    layout="wide"
)

# 2. 캐릭터 데이터 ---------------------------------------------------------
# 대표 딜러를 유형별로 분류한 예시 데이터입니다.
# 목록의 앞쪽 캐릭터일수록 이 앱에서 더 높은 우선순위를 부여합니다.
# 실제 게임의 딜량이나 티어를 측정한 값은 아닙니다.
PROFILES = {
    "격파": {
        "icon": "💥",
        "description": "적의 강인도를 빠르게 줄이고 격파·슈퍼 격파 피해를 노리는 조합",
        "dealers": ["반디", "라파", "부트힐", "설의", "소상"],
        "core": ["달리아", "망귀인", "개척자·화합", "완·매"],
        "support": ["완·매", "달리아", "망귀인", "개척자·화합", "페라", "아스타", "선데이", "브로냐"],
        "sustain": ["영사", "갤러거", "곽향", "단항·등황", "나찰", "링스"],
    },
    "전투스킬": {
        "icon": "⚔️",
        "description": "전투 스킬·강화 공격을 중심으로 행동 순서와 스킬 포인트를 지원하는 조합",
        "dealers": ["더 헤르타", "아낙사", "세이버", "제레", "경류", "단항·음월", "청작", "아를란", "후크", "단항", "연경"],
        "core": ["선데이", "스파클", "브로냐", "케리드라", "로빈", "트리비", "아스타"],
        "support": ["트리비", "스파클", "선데이", "브로냐", "케리드라", "로빈", "정운", "페라", "개척자·기억", "한아"],
        "sustain": ["단항·등황", "곽향", "어벤츄린", "나찰", "부현", "갤러거", "링스"],
    },
    "지속피해": {
        "icon": "☄️",
        "description": "감전·풍화·연소·열상 등의 지속 피해를 부여하고 연계·정산하는 조합",
        "dealers": ["카프카", "히실렌스", "블랙 스완", "삼포", "계네빈", "루카", "서벌"],
        "core": ["카프카", "히실렌스", "블랙 스완", "삼포", "계네빈", "루카", "서벌"],
        "support": ["히실렌스", "블랙 스완", "카프카", "완·매", "트리비", "로빈", "페라", "초구", "삼포", "계네빈"],
        "sustain": ["곽향", "단항·등황", "갤러거", "영사", "어벤츄린", "나찰"],
    },
    "기억": {
        "icon": "✦",
        "description": "기억 정령 또는 소환수의 피해와 행동을 지원하는 조합",
        "dealers": ["카스토리스", "에버나이트", "아글라이아", "경원"],
        "core": ["키레네", "에버나이트", "선데이", "개척자·기억", "트리비", "로빈·서머레토"],
        "support": ["개척자·기억", "트리비", "키레네", "로빈·서머레토", "선데이", "로빈", "에버나이트"],
        "sustain": ["히아킨", "곽향", "단항·등황", "어벤츄린", "나찰", "링스"],
    },
    "환락": {
        "icon": "🎭",
        "description": "아하 타임과 환락 스킬을 활용하는 환락 운명의 길 중심 조합",
        "dealers": ["은랑 LV.999", "에바네시아", "스파키", "어벤츄린·웨이브"],
        "core": ["에이언즈★아하", "효광", "개척자·환락", "스파키", "어벤츄린·웨이브"],
        "support": ["효광", "에이언즈★아하", "스파키", "개척자·환락", "어벤츄린·웨이브", "스파클"],
        "sustain": ["펄", "곽향", "히아킨", "단항·등황"],
    },
    "추가공격": {
        "icon": "⚡",
        "description": "아군의 공격 횟수와 추가 공격 발동 빈도를 늘리는 연계형 조합",
        "dealers": ["비소", "Dr. 레이시오", "운리", "클라라", "경원", "토파즈&복순이", "제이드", "헤르타", "히메코", "모제", "Mar. 7th·수렵"],
        "core": ["토파즈&복순이", "로빈", "애쉬베일", "모제", "Mar. 7th·수렵", "제이드", "트리비"],
        "support": ["로빈", "트리비", "애쉬베일", "토파즈&복순이", "모제", "Mar. 7th·수렵", "선데이", "페라"],
        "sustain": ["어벤츄린", "영사", "단항·등황", "곽향", "갤러거", "링스"],
    },
    "필살기": {
        "icon": "🌠",
        "description": "필살기 피해를 높이거나 필살기 발동에 필요한 에너지·스택을 지원하는 조합",
        "dealers": ["아케론", "아젠티", "세이버", "운리", "파이논", "아낙사", "서벌", "더 헤르타"],
        "core": ["선데이", "정운", "초구", "트리비", "브로냐", "스파클", "케리드라"],
        "support": ["정운", "선데이", "트리비", "스파클", "로빈", "케리드라", "브로냐", "페라"],
        "sustain": ["곽향", "단항·등황", "어벤츄린", "영사", "갤러거", "링스"],
    },
}

# 캐릭터별 조합 특성을 반영한 우선 추천 목록.
# 각 목록에 등장하는 캐릭터는 해당 메인 캐릭터와 함께 사용할 때 가산점을 받습니다.
PREFERRED = {
    "반디": ["달리아", "망귀인", "영사", "완·매", "갤러거", "개척자·화합"],
    "라파": ["달리아", "망귀인", "완·매", "영사", "개척자·화합"],
    "부트힐": ["망귀인", "완·매", "달리아", "브로냐", "갤러거"],
    "카프카": ["히실렌스", "블랙 스완", "곽향", "완·매"],
    "블랙 스완": ["카프카", "히실렌스", "곽향", "완·매"],
    "히실렌스": ["카프카", "블랙 스완", "곽향", "완·매"],
    "카스토리스": ["에버나이트", "히아킨", "로빈·서머레토", "키레네", "트리비", "개척자·기억"],
    "에버나이트": ["키레네", "히아킨", "개척자·기억", "로빈·서머레토", "트리비"],
    "아글라이아": ["선데이", "곽향", "로빈·서머레토", "개척자·기억", "키레네"],
    "경원": ["선데이", "로빈", "곽향", "트리비"],
    "비소": ["로빈", "토파즈&복순이", "어벤츄린", "모제", "Mar. 7th·수렵", "애쉬베일"],
    "Dr. 레이시오": ["토파즈&복순이", "모제", "페라", "로빈", "어벤츄린"],
    "운리": ["로빈", "곽향", "정운", "트리비", "링스"],
    "클라라": ["로빈", "링스", "곽향", "트리비"],
    "아케론": ["초구", "은랑", "페라", "어벤츄린", "갤러거"],
    "아젠티": ["선데이", "정운", "곽향", "트리비"],
    "세이버": ["선데이", "곽향", "트리비", "정운"],
    "단항·음월": ["스파클", "선데이", "한아", "나찰"],
    "청작": ["스파클", "한아", "부현"],
    "파이논": ["케리드라", "선데이", "브로냐", "단항·등황"],
    "아낙사": ["케리드라", "선데이", "트리비"],
    "더 헤르타": ["아낙사", "제이드", "헤르타", "트리비", "영사"],
    "은랑 LV.999": ["에이언즈★아하", "펄", "스파키", "효광", "개척자·환락"],
    "에바네시아": ["에이언즈★아하", "펄", "효광", "개척자·환락", "어벤츄린·웨이브"],
    "스파키": ["에이언즈★아하", "펄", "효광", "스파클", "개척자·환락"],
    "어벤츄린·웨이브": ["에이언즈★아하", "펄", "효광", "개척자·환락"],
}

# 대표 메인 캐릭터의 특수 요구사항.
# 일반 팀보다 우선해 적용할 후보 목록을 직접 설정할 수 있습니다.
SPECIAL = {
    ("아케론", "필살기"): {
        "core": ["초구", "은랑", "페라", "계네빈", "블랙 스완"],
        "support": ["은랑", "페라", "초구", "계네빈", "블랙 스완"],
        "sustain": ["어벤츄린", "갤러거", "영사", "부현", "단항·등황"],
    },
    ("더 헤르타", "전투스킬"): {
        "core": ["아낙사", "제이드", "헤르타", "서벌", "히메코"],
        "support": ["트리비", "로빈", "개척자·기억", "선데이", "페라"],
        "sustain": ["영사", "곽향", "어벤츄린", "단항·등황", "갤러거"],
    },
    ("더 헤르타", "필살기"): {
        "core": ["아낙사", "제이드", "헤르타", "서벌", "히메코"],
        "support": ["트리비", "로빈", "개척자·기억", "선데이", "페라"],
        "sustain": ["영사", "곽향", "어벤츄린", "단항·등황", "갤러거"],
    },
    ("카스토리스", "기억"): {
        "core": ["에버나이트", "개척자·기억", "키레네", "로빈·서머레토"],
        "support": ["로빈·서머레토", "키레네", "트리비", "개척자·기억", "에버나이트"],
        "sustain": ["히아킨", "나찰", "영사", "링스", "갤러거"],
    },
    ("에버나이트", "기억"): {
        "core": ["키레네", "개척자·기억", "카스토리스"],
        "support": ["개척자·기억", "키레네", "로빈·서머레토", "트리비", "카스토리스"],
        "sustain": ["히아킨", "나찰", "영사", "링스"],
    },
    ("경원", "추가공격"): {
        "core": ["선데이", "로빈", "트리비"],
        "support": ["로빈", "트리비", "정운", "토파즈&복순이", "선데이"],
        "sustain": ["곽향", "어벤츄린", "단항·등황", "갤러거", "나찰"],
    },
}

# 결과 화면에 표시할 캐릭터별 간단한 채용 이유.
REASONS = {
    "달리아": "슈퍼 격파 피해와 격파 파티 지원",
    "망귀인": "격파 지원 및 슈퍼 격파 활성화",
    "개척자·화합": "슈퍼 격파 피해 지원",
    "완·매": "약점 격파 효율 및 파티 피해 강화",
    "영사": "아군 회복과 격파 보조",
    "갤러거": "회복과 격파 피해 지원",
    "선데이": "행동 순서 당기기, 치명타 및 에너지 지원",
    "스파클": "스킬 포인트와 치명타 피해 지원",
    "브로냐": "행동 순서 당기기 및 공격 지원",
    "로빈": "파티 전체 피해 및 행동 지원",
    "로빈·서머레토": "기억 파티 지원",
    "트리비": "파티의 피해 증폭 지원",
    "페라": "적의 방어력 감소",
    "정운": "공격력과 필살기 에너지 지원",
    "아스타": "공격력 및 속도 지원",
    "한아": "스킬 포인트와 속도 지원",
    "케리드라": "전투 스킬 중심 딜링 지원",
    "카프카": "지속 피해 즉시 정산",
    "블랙 스완": "지속 피해 중첩과 방어력 감소",
    "히실렌스": "지속 피해 연계 및 증폭",
    "삼포": "풍화와 지속 피해 보조",
    "계네빈": "연소와 적의 받는 피해 증가",
    "루카": "열상 중심 피해 보조",
    "서벌": "감전 및 광역 피해 보조",
    "초구": "적의 받는 피해와 필살기 피해 증가",
    "은랑": "약점 부여 및 방어력 감소",
    "개척자·기억": "기억 정령을 통한 아군 행동 및 피해 지원",
    "키레네": "기억 정령과 파티 강화 지원",
    "에버나이트": "기억 정령 중심 연계 딜링",
    "카스토리스": "기억 정령과 HP 기반 딜링",
    "히아킨": "회복 및 최대 HP 강화",
    "효광": "환락 파티의 환락 피해 지원",
    "에이언즈★아하": "환락 피해와 환락 캐릭터 강화",
    "스파키": "환락 스킬과 파티 딜링 연계",
    "개척자·환락": "환락 파티 지원",
    "어벤츄린·웨이브": "환락 피해 및 환락도 지원",
    "펄": "회복 및 환락 파티 지원",
    "토파즈&복순이": "추가 공격 피해 지원과 연계 공격",
    "모제": "추가 공격 및 적의 받는 피해 증가",
    "Mar. 7th·수렵": "아군 행동과 연계하는 공격",
    "애쉬베일": "추가 공격 중심 연계 지원",
    "제이드": "공격 횟수에 따른 광역 추가 공격",
    "헤르타": "조건부 광역 추가 공격",
    "히메코": "약점 격파에 연계하는 광역 추가 공격",
    "어벤츄린": "보호막과 추가 공격",
    "단항·등황": "보호막 및 아군 지원",
    "곽향": "회복, 공격력 및 필살기 에너지 지원",
    "나찰": "회복과 안정적인 전투 유지",
    "부현": "피해 분담과 아군 보호",
    "링스": "회복, 디버프 해제 및 생존 지원",
    "아낙사": "지식 캐릭터의 광역 딜링 보조",
}

# 기존 후보를 유지하면서 성급·운명의 길 필터에서 찾을 수 있는 대표 캐릭터 보완
PROFILES["전투스킬"]["dealers"] += ["블레이드", "마이데이", "아처", "미샤", "개척자·파멸", "웰트"]
PROFILES["필살기"]["dealers"] += ["미샤"]
PROFILES["추가공격"]["dealers"] += ["블레이드"]
PROFILES["추가공격"]["core"] += ["사이퍼"]
PROFILES["전투스킬"]["support"] += ["어공", "웰트", "사이퍼"]
PROFILES["필살기"]["support"] += ["어공", "사이퍼"]
# 범용 생존 요원은 일반 유형의 후순위 대안으로 등록합니다.
# 격파/기억/환락은 전용 생존 캐릭터 우선순위를 유지합니다.
for _mode in ("전투스킬", "추가공격", "필살기", "지속피해"):
    PROFILES[_mode]["sustain"] += ["게파드", "나타샤", "백로", "Mar. 7th·보존", "개척자·보존"]

PREFERRED.update({
    "블레이드": ["브로냐", "선데이", "트리비", "히아킨", "나찰"],
    "마이데이": ["선데이", "트리비", "히아킨", "브로냐"],
    "아처": ["스파클", "한아", "선데이", "부현", "갤러거"],
})
REASONS.update({
    "Mar. 7th·보존": "보호막과 반격 지원",
    "게파드": "파티 보호막과 생존 지원",
    "나타샤": "아군 회복과 전투 안정성",
    "백로": "회복과 전투 생존 지원",
    "개척자·보존": "도발과 보호막을 통한 아군 보호",
    "개척자·파멸": "물리 속성 공격",
    "블레이드": "HP 기반 공격과 추가 공격",
    "마이데이": "HP 기반 전투 스킬 피해",
    "아처": "전투 스킬 포인트를 활용한 연속 공격",
    "미샤": "필살기 및 빙결 보조",
    "웰트": "적의 속도 저하와 행동 지연",
    "어공": "공격력 및 치명타 능력 지원",
    "사이퍼": "적의 받는 피해 증가와 추가 공격 보조",
})

# 3. 추천 알고리즘 ---------------------------------------------------------
def unique(items):
    """입력 순서를 유지하면서 중복 제거."""
    return list(dict.fromkeys(items))


DEALER_TYPES = {}
for party_type, profile in PROFILES.items():
    for name in profile["dealers"]:
        DEALER_TYPES.setdefault(name, []).append(party_type)

SUSTAINS = {name for profile in PROFILES.values() for name in profile["sustain"]}
SUPPORTS = {
    name
    for profile in PROFILES.values()
    for slot in ("core", "support")
    for name in profile[slot]
}
ALL_CHARACTERS = sorted(
    set(DEALER_TYPES) | SUSTAINS | SUPPORTS |
    {name for slots in SPECIAL.values() for pool in slots.values() for name in pool}
)

JOY_CHARACTERS = set(PROFILES["환락"]["dealers"] +
                     PROFILES["환락"]["core"] + ["펄"])


def identity(name):
    """같은 캐릭터가 운명의 길만 다른 형태라면 중복 편성을 방지합니다."""
    if name.startswith("개척자·"):
        return "개척자"
    if name.startswith("Mar. 7th·"):
        return "Mar. 7th"
    return name


def member_role(name, fixed, party_type):
    if name in fixed:
        return f"고정 캐릭터 {fixed.index(name) + 1}"
    if name in SUSTAINS:
        return "생존 / 회복"
    if party_type in DEALER_TYPES.get(name, []):
        return "딜러 / 서브딜러"
    return "서포터 / 시너지"


def mode_candidates(fixed):
    """메인 캐릭터를 기준으로 자동으로 가능한 딜링 방식을 선택합니다."""
    first_types = DEALER_TYPES.get(fixed[0], [])
    second_types = DEALER_TYPES.get(fixed[1], []) if len(fixed) == 2 else []
    if first_types and second_types:
        common = [mode for mode in first_types if mode in second_types]
        # 같은 방식이면 공통 유형 우선, 서로 다르면 1번 캐릭터 중심으로 보완
        return common or list(first_types)
    if first_types:
        return list(first_types)
    if second_types:
        return list(second_types)
    # 고정 캐릭터가 둘 다 서포터/생존 요원인 경우 일곱 유형을 비교
    return list(PROFILES)


def role_value(name, pool):
    """역할별 우선순위에 따른 점수. 비전용 고정 캐릭터는 낮은 점수로 반영."""
    if name not in pool:
        return -12
    return max(2, 30 - 3 * pool.index(name))


def score_team(team, fixed, party_type, sustain_count):
    """파티 적합도를 계산하고 필요한 딜러 특수 조건을 검사합니다."""
    profile = PROFILES[party_type]
    compatible_dealers = [name for name in team if name in profile["dealers"]]
    if not compatible_dealers:
        return None
    # 선택한 캐릭터가 해당 유형의 딜러라면 우선 메인 딜러로 사용
    selected_dealer = next((name for name in fixed if name in compatible_dealers), None)
    dealer = selected_dealer or min(compatible_dealers, key=profile["dealers"].index)
    slots = SPECIAL.get((dealer, party_type), profile)
    sustain = [name for name in team if name in SUSTAINS]
    if len(sustain) != sustain_count:
        return None

    helpers = [name for name in team if name != dealer and name not in SUSTAINS]
    # 2개의 역할을 가장 효율적으로 배정 (2명의 생존 캐릭터 고정 시 보조 1명)
    if len(helpers) == 2:
        a, b = helpers
        support_score = max(
            role_value(a, slots["core"]) + role_value(b, slots["support"]),
            role_value(b, slots["core"]) + role_value(a, slots["support"]),
        )
    elif len(helpers) == 1:
        support_score = max(role_value(helpers[0], slots["core"]),
                            role_value(helpers[0], slots["support"]))
    else:
        support_score = 0

    score = support_score + sum(role_value(name, slots["sustain"]) for name in sustain)
    score += 30 if selected_dealer else role_value(dealer, profile["dealers"])

    # 캐릭터별 추천 동료의 가산점: 중심 딜러를 가장 많이 반영
    preferred = PREFERRED.get(dealer, [])
    for name in team:
        if name in preferred:
            score += max(2, 14 - 2 * preferred.index(name))
    for other in fixed:
        if other != dealer:
            second_preferred = PREFERRED.get(other, [])
            score += sum(max(1, 6 - second_preferred.index(name))
                         for name in team if name in second_preferred)

    # 고정 캐릭터의 능력이 유형과 잘 맞는 조합을 우선
    for i, name in enumerate(fixed):
        weight = 1.0 if i == 0 else 0.85
        if name in compatible_dealers:
            score += 35 * weight
        elif name in slots["core"] or name in slots["support"]:
            score += 18 * weight
        elif name in slots["sustain"]:
            score += 8 * weight
        elif name in DEALER_TYPES:
            score -= 16 * weight

    notes = []
    # 성혼을 따로 입력하지 않으므로 대표적인 명함 편성 조건을 우선 평가.
    # 두 고정 캐릭터가 충돌하더라도 둘 다 제거하지 않고 차선 조합으로 남깁니다.
    if "아케론" in team:
        nihility_count = sum(
            CHARACTER_META[name][1] == "공허"
            for name in team if name != "아케론"
        )
        if nihility_count < 2:
            score -= 45
            notes.append("아케론의 공허 동료 2명 권장 조건을 충족하지 못한 조합")
        if "곽향" in team:
            score -= 12
    if "더 헤르타" in team and not any(
        CHARACTER_META[name][1] == "지식" for name in team if name != "더 헤르타"
    ):
        score -= 40
        notes.append("더 헤르타의 추가 지식 캐릭터 권장 조건을 충족하지 못한 조합")
    if party_type == "지속피해":
        score += 12 if "카프카" in team else -10
    if party_type == "환락":
        score += 7 * sum(name in JOY_CHARACTERS for name in team)
    if "카스토리스" in team and party_type == "기억" and "히아킨" in team:
        score += 15
    if "부트힐" in team and party_type == "격파" and "브로냐" in team:
        score += 8
    return score, notes


def recommend_teams(main, second=None, count=5):
    """고정 캐릭터 1~2명을 반드시 포함하고, 자동 판별한 유형의 4인 팀 5개 반환."""
    fixed = [main] + ([second] if second else [])
    if not all(name in ALL_CHARACTERS for name in fixed):
        return []
    if len({identity(name) for name in fixed}) != len(fixed):
        return []

    # 두 생존 캐릭터를 직접 고정한 경우만 2생존을 허용
    sustain_count = max(1, sum(name in SUSTAINS for name in fixed))
    candidates = {}
    for party_type in mode_candidates(fixed):
        profile = PROFILES[party_type]
        pool = unique(profile["dealers"] + profile["core"] + profile["support"] + profile["sustain"])
        # 전문 조합의 후보도 포함합니다.
        for (dealer, mode), special in SPECIAL.items():
            if mode == party_type:
                pool = unique(pool + special["core"] + special["support"] + special["sustain"])
        fixed_identities = {identity(name) for name in fixed}
        pool = [name for name in pool if identity(name) not in fixed_identities]

        for additional in combinations(pool, 4 - len(fixed)):
            team = tuple(fixed) + additional
            if len({identity(name) for name in team}) != 4:
                continue
            if sum(name in SUSTAINS for name in team) != sustain_count:
                continue
            scored = score_team(team, fixed, party_type, sustain_count)
            if scored is None:
                continue
            score, notes = scored
            # 유형이나 순서만 다른 동일한 파티는 하나만 유지
            key = frozenset(team)
            if key not in candidates or candidates[key][0] < score:
                candidates[key] = (score, team, party_type, notes)

    ranked = sorted(candidates.values(), key=lambda item: (-item[0], len(item[3]), item[1], item[2]))
    return [
        {"team": list(team), "party_type": party_type, "notes": notes}
        for _, team, party_type, notes in ranked[:count]
    ]


# 프로필 이미지: 공개 커뮤니티 데이터의 캐릭터 ID를 사용합니다.
# 이미지를 인터넷에서 불러오므로 별도로 다운로드할 파일은 없습니다.
# 개척자는 운명의 길별 남성 개척자 아이콘을 기본으로 사용합니다.
PORTRAIT_BASE = "https://raw.githubusercontent.com/Mar-7th/StarRailRes/master/icon/character/"
PORTRAIT_IDS = {
    "Dr. 레이시오": "1305",
    "Mar. 7th·보존": "1001",
    "Mar. 7th·수렵": "1224",
    "개척자·기억": "8007",
    "개척자·보존": "8003",
    "개척자·파멸": "8001",
    "개척자·화합": "8005",
    "개척자·환락": "8009",
    "갤러거": "1301",
    "게파드": "1104",
    "경류": "1212",
    "경원": "1204",
    "계네빈": "1210",
    "곽향": "1217",
    "나찰": "1203",
    "나타샤": "1105",
    "단항": "1002",
    "단항·등황": "1414",
    "단항·음월": "1213",
    "달리아": "1321",
    "더 헤르타": "1401",
    "라파": "1317",
    "로빈": "1309",
    "로빈·서머레토": "1512",
    "루카": "1111",
    "링스": "1110",
    "마이데이": "1404",
    "망귀인": "1225",
    "모제": "1223",
    "미샤": "1312",
    "반디": "1310",
    "백로": "1211",
    "부트힐": "1315",
    "부현": "1208",
    "브로냐": "1101",
    "블랙 스완": "1307",
    "블레이드": "1205",
    "비소": "1220",
    "사이퍼": "1406",
    "삼포": "1108",
    "서벌": "1103",
    "선데이": "1313",
    "설의": "1214",
    "세이버": "1014",
    "소상": "1206",
    "스파클": "1306",
    "스파키": "1501",
    "아글라이아": "1402",
    "아낙사": "1405",
    "아를란": "1008",
    "아스타": "1009",
    "아젠티": "1302",
    "아처": "1015",
    "아케론": "1308",
    "애쉬베일": "1504",
    "어공": "1207",
    "어벤츄린": "1304",
    "어벤츄린·웨이브": "1513",
    "에바네시아": "1505",
    "에버나이트": "1413",
    "에이언즈★아하": "1511",
    "연경": "1209",
    "영사": "1222",
    "완·매": "1303",
    "운리": "1221",
    "웰트": "1004",
    "은랑": "1006",
    "은랑 LV.999": "1506",
    "정운": "1202",
    "제레": "1102",
    "제이드": "1314",
    "청작": "1201",
    "초구": "1218",
    "카스토리스": "1407",
    "카프카": "1005",
    "케리드라": "1412",
    "클라라": "1107",
    "키레네": "1415",
    "토파즈&복순이": "1112",
    "트리비": "1403",
    "파이논": "1408",
    "펄": "1503",
    "페라": "1106",
    "한아": "1215",
    "헤르타": "1013",
    "효광": "1502",
    "후크": "1109",
    "히메코": "1003",
    "히실렌스": "1410",
    "히아킨": "1409",
}

# 이미지와 동일한 캐릭터 ID의 성급·운명의 길 데이터를 수동 내장합니다.
# StarRailRes 한국어 캐릭터 정보 기준, 외부 API 호출 없이 필터 작동.
CHARACTER_META = {
    "Dr. 레이시오": (5, "수렵"),
    "Mar. 7th·보존": (4, "보존"),
    "Mar. 7th·수렵": (4, "수렵"),
    "개척자·기억": (5, "기억"),
    "개척자·보존": (5, "보존"),
    "개척자·파멸": (5, "파멸"),
    "개척자·화합": (5, "화합"),
    "개척자·환락": (5, "환락"),
    "갤러거": (4, "풍요"),
    "게파드": (5, "보존"),
    "경류": (5, "파멸"),
    "경원": (5, "지식"),
    "계네빈": (4, "공허"),
    "곽향": (5, "풍요"),
    "나찰": (5, "풍요"),
    "나타샤": (4, "풍요"),
    "단항": (4, "수렵"),
    "단항·등황": (5, "보존"),
    "단항·음월": (5, "파멸"),
    "달리아": (5, "공허"),
    "더 헤르타": (5, "지식"),
    "라파": (5, "지식"),
    "로빈": (5, "화합"),
    "로빈·서머레토": (5, "기억"),
    "루카": (4, "공허"),
    "링스": (4, "풍요"),
    "마이데이": (5, "파멸"),
    "망귀인": (5, "공허"),
    "모제": (4, "수렵"),
    "미샤": (4, "파멸"),
    "반디": (5, "파멸"),
    "백로": (5, "풍요"),
    "부트힐": (5, "수렵"),
    "부현": (5, "보존"),
    "브로냐": (5, "화합"),
    "블랙 스완": (5, "공허"),
    "블레이드": (5, "파멸"),
    "비소": (5, "수렵"),
    "사이퍼": (5, "공허"),
    "삼포": (4, "공허"),
    "서벌": (4, "지식"),
    "선데이": (5, "화합"),
    "설의": (4, "파멸"),
    "세이버": (5, "파멸"),
    "소상": (4, "수렵"),
    "스파클": (5, "화합"),
    "스파키": (5, "환락"),
    "아글라이아": (5, "기억"),
    "아낙사": (5, "지식"),
    "아를란": (4, "파멸"),
    "아스타": (4, "화합"),
    "아젠티": (5, "지식"),
    "아처": (5, "수렵"),
    "아케론": (5, "공허"),
    "애쉬베일": (5, "수렵"),
    "어공": (4, "화합"),
    "어벤츄린": (5, "보존"),
    "어벤츄린·웨이브": (5, "환락"),
    "에바네시아": (5, "환락"),
    "에버나이트": (5, "기억"),
    "에이언즈★아하": (5, "환락"),
    "연경": (5, "수렵"),
    "영사": (5, "풍요"),
    "완·매": (5, "화합"),
    "운리": (5, "파멸"),
    "웰트": (5, "공허"),
    "은랑": (5, "공허"),
    "은랑 LV.999": (5, "환락"),
    "정운": (4, "화합"),
    "제레": (5, "수렵"),
    "제이드": (5, "지식"),
    "청작": (4, "지식"),
    "초구": (5, "공허"),
    "카스토리스": (5, "기억"),
    "카프카": (5, "공허"),
    "케리드라": (5, "화합"),
    "클라라": (5, "파멸"),
    "키레네": (5, "기억"),
    "토파즈&복순이": (5, "수렵"),
    "트리비": (5, "화합"),
    "파이논": (5, "파멸"),
    "펄": (5, "환락"),
    "페라": (4, "공허"),
    "한아": (4, "화합"),
    "헤르타": (4, "지식"),
    "효광": (5, "환락"),
    "후크": (4, "파멸"),
    "히메코": (5, "지식"),
    "히실렌스": (5, "공허"),
    "히아킨": (5, "기억"),
}
RARITY_OPTIONS = ["선택 안 함", "4성", "5성"]
PATH_OPTIONS = ["선택 안 함", "보존", "수렵", "파멸", "지식", "화합", "공허", "풍요", "기억", "환락"]


def filter_characters(rarity, path, excluded=None):
    """'선택 안 함'은 해당 조건을 적용하지 않고 모든 등록 캐릭터를 보여 줍니다."""
    excluded_id = identity(excluded) if excluded else None
    return [
        name for name in ALL_CHARACTERS
        if identity(name) != excluded_id
        and (rarity == "선택 안 함" or str(CHARACTER_META[name][0]) + "성" == rarity)
        and (path == "선택 안 함" or CHARACTER_META[name][1] == path)
    ]


def character_label(name, optional=False):
    if name is None:
        return "선택 안 함" if optional else "캐릭터 선택"
    rarity, path = CHARACTER_META[name]
    return f"{name} · {rarity}성 · {path}"


def character_picker(slot, optional=False, excluded=None):
    """각 고정 캐릭터마다 별도의 성급·운명의 길 필터를 제공합니다."""
    col1, col2 = st.columns(2)
    with col1:
        rarity = st.selectbox("성급", RARITY_OPTIONS, key=f"rarity_{slot}")
    with col2:
        path = st.selectbox("운명의 길", PATH_OPTIONS, key=f"path_{slot}")

    available = filter_characters(rarity, path, excluded)
    key = f"main_{slot}"
    # 필터 변경으로 기존 선택이 숨겨지면 임의의 캐릭터를 고르지 않고 비웁니다.
    if st.session_state.get(key) not in available:
        st.session_state[key] = None

    selected = st.selectbox(
        f"메인 캐릭터 {slot}" + (" (선택)" if optional else " (필수)"),
        [None] + available,
        key=key,
        format_func=lambda name: character_label(name, optional),
        help="이 칸에서 고른 캐릭터는 모든 결과에 고정됩니다.",
    )
    if not available:
        st.warning("선택한 조건의 캐릭터가 없습니다. 필터를 변경해 주세요.")
    else:
        st.caption(f"검색 가능한 캐릭터 {len(available)}명")
    return selected


def portrait_html(name):
    """캐릭터 프로필 이미지와 접근성용 대체 문구를 반환합니다."""
    character_id = PORTRAIT_IDS.get(name)
    if not character_id:
        return '<div class="portrait portrait-empty">✦</div>'
    url = PORTRAIT_BASE + character_id + ".png"
    return (
        f'<div class="portrait">'
        f'<img src="{escape(url, quote=True)}" alt="{escape(name, quote=True)} 프로필" '
        f'loading="lazy" decoding="async">'
        f'</div>'
    )


def render_team_card(rank, result, fixed):
    """줄바꿈 없는 HTML로 4인 파티, 고정 표시, 유형 아이콘을 렌더링합니다."""
    team = result["team"]
    party_type = result["party_type"]
    member_cards = []
    for name in team:
        role = member_role(name, fixed, party_type)
        reason = (
            "선택한 캐릭터를 그대로 편성"
            if name in fixed
            else REASONS.get(name, f"{party_type} 유형 딜링 보조")
        )
        member_class = "member fixed" if name in fixed else "member"
        rarity, path = CHARACTER_META[name]
        stars_class = "rarity five" if rarity == 5 else "rarity four"
        member_cards.append(
            f'<div class="{member_class}">'
            f'{portrait_html(name)}'
            f'<div class="member-name">{escape(name)}</div>'
            f'<div class="{stars_class}">{rarity}★ <span>· {escape(path)}</span></div>'
            f'<div class="member-role">{escape(role)}</div>'
            f'<div class="member-reason">{escape(reason)}</div>'
            f'</div>'
        )

    card_class = "team-card best" if rank == 1 else "team-card"
    rank_note = "가장 높은 추천 우선순위" if rank == 1 else "대체 조합"
    star = "✦ " if rank == 1 else ""
    profile = PROFILES[party_type]
    tooltip = escape(party_type + " · " + profile["description"], quote=True)
    notes = "".join(
        f'<div class="condition-note">⚠ {escape(note)}</div>'
        for note in result.get("notes", [])
    )
    return (
        f'<div class="{card_class}">'
        f'<div class="team-title">{star}{rank}위 <span>{rank_note}</span>'
        f'<span class="type-icon" title="{tooltip}" aria-label="{tooltip}" tabindex="0">'
        f'{profile["icon"]}</span></div>'
        f'<div class="members">{"".join(member_cards)}</div>'
        f'{notes}</div>'
    )


# 4. 우주 여행 느낌의 독자적인 테마 ---------------------------------------
# Streamlit의 st.markdown을 사용한 CSS입니다. 외부 이미지나 라이브러리 없음.
st.markdown("""
<style>
    .stApp {
        background:
            radial-gradient(ellipse at 83% 10%, rgba(69,72,148,.32), transparent 40%),
            radial-gradient(ellipse at 8% 42%, rgba(29,90,122,.22), transparent 45%),
            radial-gradient(1px 1px at 22px 38px, #b0d4ff 99%, transparent) 0 0 / 151px 113px,
            radial-gradient(1px 1px at 80px 20px, #f5d58c 99%, transparent) 0 0 / 211px 173px,
            #080e20;
        color: #eaf2ff;
    }
    [data-testid="stHeader"] {
        background: transparent;
    }
    .block-container {
        max-width: 1120px;
        padding-top: 2.4rem;
        padding-bottom: 4rem;
    }
    h1, h2, h3, p, label, [data-testid="stMarkdownContainer"] {
        color: #eaf2ff !important;
    }
    [data-testid="stCaptionContainer"] p {
        color: #b2c6e5 !important;
    }
    .hero {
        padding: 32px 32px 28px;
        background: linear-gradient(105deg, rgba(19,31,58,.97), rgba(34,39,86,.78));
        border: 1px solid #607da4;
        border-radius: 18px;
        margin-bottom: 28px;
        box-shadow: 0 10px 30px rgba(0,0,0,.25);
    }
    .hero .eyebrow {
        color: #ffda91;
        letter-spacing: .25em;
        font-size: 12px;
        font-weight: 700;
    }
    .hero h1 {
        margin: 9px 0;
        font-size: clamp(27px, 4vw, 42px);
    }
    .hero p {
        margin: 8px 0 0;
        color: #b2c6e5 !important;
        font-size: 15px;
    }
    div[data-baseweb="select"] > div {
        background-color: #16243d !important;
        color: #edf5ff !important;
        border: 1px solid #4d7097 !important;
        border-radius: 8px !important;
    }
    div[data-baseweb="select"] span, div[data-baseweb="select"] input,
    div[data-baseweb="select"] svg {
        color: #edf5ff !important;
        fill: #edf5ff !important;
    }
    div[data-baseweb="popover"] ul { background: #16243d !important; color: #edf5ff !important; }
    div[data-baseweb="popover"] li { color: #edf5ff !important; }
    div[data-baseweb="popover"] li:hover { background: #2c4262 !important; }
    [data-testid="stForm"], .st-key-party_settings {
        border: 1px solid #405b81;
        background: rgba(16,25,47,.88);
        padding: 1.2rem;
        border-radius: 14px;
    }
    .stButton button, .stFormSubmitButton button {
        color: #101b30 !important;
        background: linear-gradient(95deg, #b4dbff, #e4c884) !important;
        border: 0 !important;
        border-radius: 8px;
        min-height: 3.2rem;
        font-size: 1.05rem !important;
        font-weight: 750 !important;
    }
    .stButton button p, .stFormSubmitButton button p {
        color: #101b30 !important;
        font-size: 1.05rem !important;
        font-weight: 750 !important;
    }
    .stButton button:hover, .stFormSubmitButton button:hover {
        filter: brightness(1.12);
    }
    .team-card {
        background: linear-gradient(110deg, rgba(19,31,54,.98), rgba(24,35,66,.94));
        border: 1px solid #405a80;
        border-radius: 15px;
        padding: 18px;
        margin-bottom: 16px;
    }
    .team-card.best {
        border: 1px solid #eac578;
        box-shadow: 0 0 20px rgba(234,197,120,.13);
    }
    .team-title {
        display: flex;
        align-items: center;
        gap: 10px;
        color: #f2d593;
        font-weight: 700;
        font-size: 18px;
        margin-bottom: 14px;
    }
    .team-title span {
        color: #a9bfdb;
        font-size: 12px;
        font-weight: 500;
    }
    .team-title .type-icon {
        margin-left: auto;
        font-size: 20px;
        line-height: 1;
        color: #f4dca0;
        border: 1px solid #607da4;
        border-radius: 8px;
        background: rgba(12, 24, 48, .85);
        padding: 7px 9px;
        cursor: help;
    }
    .rarity { font-size: 11px; margin-bottom: 5px; font-weight: 700; }
    .rarity.five { color: #eac578; }
    .rarity.four { color: #c0a3ef; }
    .rarity span { color: #b4c3db; font-weight: 400; }
    .condition-note { color: #e8c88b; font-size: 12px; margin-top: 10px; }
    .members {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 9px;
    }
    .member {
        border: 1px solid #3b557c;
        border-radius: 10px;
        background: rgba(8,16,34,.7);
        padding: 13px 11px;
        min-width: 0;
        overflow-wrap: anywhere;
    }
    .member.fixed { border-color: #d0b777; }
    .portrait {
        width: 100%;
        max-width: 144px;
        aspect-ratio: 1 / 1;
        margin: 0 auto 11px;
        display: flex;
        align-items: center;
        justify-content: center;
        overflow: hidden;
        border: 1px solid #6384ad;
        border-radius: 11px;
        background:
            radial-gradient(ellipse at 50% 38%, rgba(110,152,218,.40), transparent 68%),
            linear-gradient(145deg, #273852, #101a32);
        box-shadow: inset 0 0 14px rgba(110,152,218,.13);
    }
    .member.fixed .portrait {
        border-color: #e1c17d;
        background:
            radial-gradient(ellipse at 50% 38%, rgba(234,197,120,.34), transparent 68%),
            linear-gradient(145deg, #3b3a49, #192338);
    }
    .portrait img {
        display: block;
        width: 100%;
        height: 100%;
        object-fit: contain;
        color: #b4c3db;
        font-size: 12px;
        text-align: center;
    }
    .portrait-empty {
        color: #c9d8ed;
        font-size: 40px;
    }
    .member-name {
        color: #f1f7ff;
        font-size: 16px;
        font-weight: 700;
        margin-bottom: 5px;
    }
    .member-role { color: #8ed6f0; font-size: 12px; margin-bottom: 7px; }
    .member.fixed .member-role { color: #eac578; }
    .member-reason { color: #b4c3db; font-size: 12px; line-height: 1.5; }
    @media (max-width: 650px) {
        .members { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        .hero { padding: 22px; }
    }
</style>
""", unsafe_allow_html=True)

# 5. 세션 상태 초기화 ------------------------------------------------------
# 필터·선택·최근 추천 결과가 같은 세션의 재실행에도 유지되도록 저장합니다.
for slot in (1, 2):
    if f"rarity_{slot}" not in st.session_state:
        st.session_state[f"rarity_{slot}"] = "선택 안 함"
    if f"path_{slot}" not in st.session_state:
        st.session_state[f"path_{slot}"] = "선택 안 함"
    if f"main_{slot}" not in st.session_state:
        st.session_state[f"main_{slot}"] = None

if "recommendation" not in st.session_state:
    st.session_state.recommendation = None
elif st.session_state.recommendation and "fixed" not in st.session_state.recommendation:
    # 이전 버전에서 남은 결과 형식은 새 에러 없이 초기화합니다.
    st.session_state.recommendation = None

# 6. 입력 화면 -------------------------------------------------------------
st.markdown("""
<div class="hero">
    <div class="eyebrow">STELLAR TEAM PLANNER</div>
    <h1>✦ 스타레일 추천덱</h1>
    <p>함께 여정을 떠날 캐릭터를 선택하고, 나만의 4인 파티를 찾아보세요.</p>
</div>
""", unsafe_allow_html=True)

st.subheader("파티 설정")
# 필터가 바뀌자마자 선택 목록을 변경하기 위해 기존 st.form을 일반 컨테이너로 변경.
try:
    settings_container = st.container(border=True, key="party_settings")
except TypeError:
    # key 옵션을 지원하지 않는 이전 Streamlit 버전도 동작
    settings_container = st.container(border=True)

with settings_container:
    left, right = st.columns(2, gap="large")
    with left:
        st.markdown("**메인 캐릭터 1**")
        main = character_picker(1)
    with right:
        st.markdown("**메인 캐릭터 2** · 선택 사항")
        second = character_picker(2, optional=True, excluded=main)
    submitted = st.button(
        "✦  추천덱 탐색", use_container_width=True, disabled=main is None
    )

if submitted and main:
    st.session_state.recommendation = {
        "fixed": [main] + ([second] if second else []),
        "teams": recommend_teams(main, second),
    }

# 7. 결과 화면 -------------------------------------------------------------
result = st.session_state.recommendation
if result is None:
    st.info("메인 캐릭터를 먼저 선택하고 추천덱 탐색 버튼을 눌러 주세요.")
else:
    fixed = result["fixed"]
    teams = result["teams"]
    st.subheader(" · ".join(fixed) + " 추천덱")
    st.caption("각 추천덱의 오른쪽 상단 아이콘에 마우스를 올리면 딜링 방식을 확인할 수 있습니다.")

    current_fixed = [main] + ([second] if second else []) if main else []
    if current_fixed != fixed:
        st.info("현재 선택이 변경되었습니다. 새 조건을 적용하려면 추천덱 탐색을 다시 눌러 주세요.")

    if len(fixed) == 2:
        first_types = DEALER_TYPES.get(fixed[0], [])
        second_types = DEALER_TYPES.get(fixed[1], [])
        if first_types and second_types and not set(first_types).intersection(second_types):
            st.warning("두 고정 캐릭터의 대표 딜링 방식이 달라 1번 캐릭터 중심의 보완 조합으로 추천합니다.")
        if all(name in SUSTAINS for name in fixed):
            st.warning("두 생존 캐릭터를 모두 고정했으므로 공격 효율보다 생존을 우선한 조합입니다.")

    if not teams:
        st.warning("조건을 충족하는 조합이 없습니다. 고정 캐릭터를 변경해 주세요.")

    for rank, team_result in enumerate(teams, start=1):
        card_html = render_team_card(rank, team_result, fixed)
        if hasattr(st, "html"):
            st.html(card_html)
        else:
            st.markdown(card_html, unsafe_allow_html=True)

    st.caption(
        "추천 순위는 유형별 후보 우선순위와 캐릭터 간 시너지를 기반으로 한 "
        "예시 규칙이며, 실측 DPS·공식 티어 순위가 아닙니다."
    )

# 8. 도움말 및 데이터 출처 --------------------------------------------------
with st.expander("추천 기준 및 참고 자료"):
    st.write(
        "선택한 메인 캐릭터 1명 또는 2명을 먼저 고정하고, 자동으로 유형을 판단해 "
        "딜러·서포터·생존 캐릭터를 조합합니다. 중복 편성을 제외한 시너지 중심 5개 파티를 보여줍니다."
    )
    st.write(
        "일반 전투의 4인 구성 기준입니다. 캐릭터별 성혼·광추·유물·속도·보유 현황, "
        "적 약점, 콘텐츠별 특수 규칙 및 무생존 조합은 반영하지 않습니다. "
        f"현재 {len(ALL_CHARACTERS)}명의 대표 캐릭터를 수동 등록한 데이터로 최신 게임 전체 캐릭터를 보장하지 않습니다."
    )
    st.markdown(
        "- [파티 유형 참고 자료](https://d.namu.moe/w/붕괴:%20스타레일/캐릭터/파티%20유형)\n"
        "- [HoYoWiki: 에이언즈★아하](https://wiki.hoyolab.com/m/hsr/entry/10393?lang=ko-kr)"
    )
    st.markdown(
        "- [캐릭터 프로필 이미지 출처: StarRailRes](https://github.com/Mar-7th/StarRailRes)"
    )
    st.caption(
        "비공식 팬메이드 도구 · 캐릭터 이미지의 권리는 원 권리자에게 있습니다. "
        "프로필 이미지는 외부 서버에서 불러오며 인터넷 연결이 필요합니다."
    )
