import streamlit as st
import pandas as pd
import datetime

# 페이지 기본 설정
st.set_page_config(page_title="서울시 기온 분석", page_icon="☀️", layout="wide")

# ---------------------------
# 커스텀 CSS로 디자인 꾸미기
# ---------------------------
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(180deg, #fef6e4 0%, #ffffff 40%);
    }
    .main-title {
        font-size: 2.4rem;
        font-weight: 800;
        color: #d35400;
        text-align: center;
        margin-bottom: 0.2rem;
    }
    .sub-caption {
        text-align: center;
        color: #7f8c8d;
        font-size: 1.05rem;
        margin-bottom: 1.5rem;
    }
    .card {
        background-color: white;
        padding: 1.5rem;
        border-radius: 16px;
        box-shadow: 0 4px 14px rgba(0,0,0,0.08);
        margin-bottom: 1.2rem;
    }
    div[data-testid="stMetric"] {
        background-color: #fff5e6;
        border: 1px solid #ffd8a8;
        border-radius: 14px;
        padding: 1rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }
    div[data-testid="stMetricLabel"] {
        font-weight: 600;
        color: #d35400;
    }
    div[data-testid="stMetricValue"] {
        color: #c0392b;
        font-weight: 800;
    }
    h3 {
        color: #34495e;
        border-left: 5px solid #f39c12;
        padding-left: 10px;
    }
    hr {
        border-top: 2px solid #f4e3c1;
    }
    .highlight-box {
        background-color: #fdebd0;
        border-left: 6px solid #e67e22;
        padding: 12px 18px;
        border-radius: 10px;
        font-size: 1.05rem;
        margin-top: 10px;
        margin-bottom: 10px;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------
# 상단 타이틀 영역
# ---------------------------
st.markdown('<div class="main-title">☀️ 서울시 가장 더웠던 해 찾기</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-caption">비교하고 싶은 월·일을 선택하면, 역대 해당 기간 동안 가장 더웠던 연도를 분석합니다.</div>', unsafe_allow_html=True)

# ---------------------------
# 사이드바: 사용법 안내
# ---------------------------
with st.sidebar:
    st.header("📌 사용 방법")
    st.write("""
    1. **시작일**과 **종료일**(월-일 기준)을 선택하세요.
    2. 선택한 기간에 대해 **연도별 평균 기온**을 비교합니다.
    3. 가장 더웠던 해가 아래 카드와 표에서 강조됩니다.
    """)
    st.info("💡 예: 매년 7월 15일 ~ 8월 15일 사이 무더위를 비교해보세요!")

# ---------------------------
# 데이터 로드 및 전처리
# ---------------------------
@st.cache_data
def load_data():
    try:
        df = pd.read_csv("seoul.csv", encoding="utf-8-sig")
    except UnicodeDecodeError:
        df = pd.read_csv("seoul.csv", encoding="cp949")

    df.columns = df.columns.str.strip()

    date_col = [col for col in df.columns if "날짜" in col or "date" in col.lower()][0]

    df[date_col] = df[date_col].astype(str).str.strip()
    df = df[df[date_col] != ""]

    df["날짜_dt"] = pd.to_datetime(df[date_col], errors="coerce")
    df = df.dropna(subset=["날짜_dt"])

    df["연도"] = df["날짜_dt"].dt.year
    df["월일"] = df["날짜_dt"].dt.strftime("%m-%d")

    temp_cols = [col for col in df.columns if "최고기온" in col]
    if not temp_cols:
        temp_cols = [col for col in df.columns if "평균기온" in col]

    temp_col = temp_cols[0]
    df[temp_col] = pd.to_numeric(df[temp_col], errors="coerce")

    return df, temp_col

try:
    df, temp_col = load_data()

    # ---------------------------
    # UI: 기간 선택 (카드 스타일)
    # ---------------------------
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("📅 조회 기간 선택")
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input(
            "시작일",
            value=datetime.date(2024, 7, 15),
            min_value=datetime.date(2024, 1, 1),
            max_value=datetime.date(2024, 12, 31)
        )
    with col2:
        end_date = st.date_input(
            "종료일",
            value=datetime.date(2024, 8, 15),
            min_value=datetime.date(2024, 1, 1),
            max_value=datetime.date(2024, 12, 31)
        )
    st.markdown('</div>', unsafe_allow_html=True)

    start_md = start_date.strftime("%m-%d")
    end_md = end_date.strftime("%m-%d")

    if start_md <= end_md:
        filtered_df = df[(df["월일"] >= start_md) & (df["월일"] <= end_md)]
    else:
        filtered_df = df[(df["월일"] >= start_md) | (df["월일"] <= end_md)]

    yearly_avg = filtered_df.groupby("연도")[temp_col].mean().reset_index()
    yearly_avg = yearly_avg.dropna().sort_values("연도")

    if not yearly_avg.empty:
        hottest_row = yearly_avg.loc[yearly_avg[temp_col].idxmax()]
        hottest_year = int(hottest_row["연도"])
        hottest_temp = round(hottest_row[temp_col], 2)

        coldest_row = yearly_avg.loc[yearly_avg[temp_col].idxmin()]
        coldest_year = int(coldest_row["연도"])
        coldest_temp = round(coldest_row[temp_col], 2)

        overall_avg = round(yearly_avg[temp_col].mean(), 2)

        # ---------------------------
        # 핵심 정보 강조 (Metric 카드)
        # ---------------------------
        st.divider()
        m1, m2, m3 = st.columns(3)
        m1.metric(label="🔥 가장 더웠던 해", value=f"{hottest_year}년", delta=f"{hottest_temp} ℃")
        m2.metric(label="❄️ 가장 덜 더웠던 해", value=f"{coldest_year}년", delta=f"{coldest_temp} ℃", delta_color="inverse")
        m3.metric(label="📈 전체 평균 기온", value=f"{overall_avg} ℃")

        st.markdown(
            f'<div class="highlight-box">🔥 <b>{hottest_year}년</b>이 '
            f'{start_md} ~ {end_md} 기간 동안 평균 <b>{hottest_temp}℃</b>로 가장 더웠습니다!</div>',
            unsafe_allow_html=True
        )

        # ---------------------------
        # 막대그래프 (Streamlit 내장 차트)
        # ---------------------------
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader(f"📊 연도별 평균 기온 ({start_md} ~ {end_md})")

        chart_df = yearly_avg.set_index("연도")[[temp_col]]
        st.bar_chart(chart_df, color="#e67e22", height=420)

        st.caption(f"🔎 그래프에서 가장 높은 막대가 **{hottest_year}년**입니다.")
        st.markdown('</div>', unsafe_allow_html=True)

        # ---------------------------
        # 선 그래프 (추이 확인용)
        # ---------------------------
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("📈 연도별 기온 변화 추이")
        st.line_chart(chart_df, color="#c0392b", height=350)
        st.markdown('</div>', unsafe_allow_html=True)

        # ---------------------------
        # 원본 데이터 확인 (강조 포함)
        # ---------------------------
        with st.expander("🔍 연도별 상세 데이터 보기"):
            display_df = yearly_avg.rename(columns={temp_col: f"{temp_col}(℃)"}).round(2)

            def highlight_hottest(row):
                if int(row["연도"]) == hottest_year:
                    return ["background-color: #fadbd8"] * len(row)
                return [""] * len(row)

            st.dataframe(
                display_df.style.apply(highlight_hottest, axis=1),
                use_container_width=True
            )

    else:
        st.warning("선택한 기간에 해당하는 데이터가 없습니다.")

except Exception as e:
    st.error(f"데이터를 읽는 중 오류가 발생했습니다: {e}")
