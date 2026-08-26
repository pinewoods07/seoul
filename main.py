import streamlit as st
import pandas as pd
import datetime
import calendar

# 페이지 기본 설정
st.set_page_config(page_title="서울시 기온 분석", page_icon="☀️", layout="wide")

# ---------------------------
# 커스텀 CSS로 디자인 꾸미기
# ---------------------------
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(180deg, #fff9f0 0%, #ffffff 35%);
    }
    .main-title {
        font-size: 2.5rem;
        font-weight: 800;
        color: #d35400;
        text-align: center;
        margin-bottom: 0.1rem;
        letter-spacing: -1px;
    }
    .sub-caption {
        text-align: center;
        color: #909497;
        font-size: 1.05rem;
        margin-bottom: 1.8rem;
    }
    .card {
        background-color: white;
        padding: 1.6rem 1.8rem;
        border-radius: 18px;
        box-shadow: 0 6px 18px rgba(0,0,0,0.06);
        margin-bottom: 1.4rem;
        border: 1px solid #f5e6d3;
    }
    div[data-testid="stMetric"] {
        background: linear-gradient(135deg, #fff5e6 0%, #ffe8cc 100%);
        border: 1px solid #ffd8a8;
        border-radius: 16px;
        padding: 1.1rem;
        box-shadow: 0 3px 10px rgba(0,0,0,0.05);
    }
    div[data-testid="stMetricLabel"] {
        font-weight: 700;
        color: #d35400;
        font-size: 0.95rem;
    }
    div[data-testid="stMetricValue"] {
        color: #c0392b;
        font-weight: 800;
        font-size: 1.7rem;
    }
    h3 {
        color: #34495e;
        border-left: 5px solid #f39c12;
        padding-left: 12px;
        font-size: 1.25rem;
    }
    hr { border-top: 2px solid #f4e3c1; }

    .highlight-box {
        background: linear-gradient(90deg, #fdebd0 0%, #fff5e6 100%);
        border-left: 6px solid #e67e22;
        padding: 16px 20px;
        border-radius: 12px;
        font-size: 1.1rem;
        margin: 10px 0 20px 0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.04);
    }
    .info-note {
        background-color: #eaf2f8;
        border-left: 5px solid #5dade2;
        padding: 10px 16px;
        border-radius: 10px;
        font-size: 0.92rem;
        color: #2874a6;
        margin-bottom: 1rem;
    }

    .stTabs [data-baseweb="tab-list"] { gap: 10px; }
    .stTabs [data-baseweb="tab"] {
        background-color: #fff5e6;
        border-radius: 10px 10px 0 0;
        padding: 10px 20px;
        font-weight: 600;
        color: #d35400;
    }
    .stTabs [aria-selected="true"] {
        background-color: #e67e22 !important;
        color: white !important;
    }

    .rank-badge {
        display: inline-block;
        width: 28px;
        height: 28px;
        border-radius: 50%;
        background-color: #e67e22;
        color: white;
        text-align: center;
        line-height: 28px;
        font-weight: 700;
        margin-right: 8px;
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
    1. **월/일**을 선택하세요. (연도는 신경 쓰지 않아도 됩니다!)
    2. 선택한 기간에 대해 **연도별 평균 기온**을 비교합니다.
    3. 가장 더웠던 해가 카드, 그래프, 랭킹에서 강조됩니다.
    """)
    st.info("💡 예: 매년 7월 15일 ~ 8월 15일 사이 무더위를 비교해보세요!")
    st.divider()
    st.caption("Made with ❤️ using Streamlit")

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


def get_weather_emoji(temp):
    if temp >= 33:
        return "🥵"
    elif temp >= 28:
        return "😓"
    elif temp >= 20:
        return "🙂"
    else:
        return "🧊"


try:
    df, temp_col = load_data()

    # ---------------------------
    # UI: 월/일 선택 (연도 없는 선택 위젯)
    # ---------------------------
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("📅 조회 기간 선택 (월/일만 선택하세요)")
    st.markdown(
        '<div class="info-note">ℹ️ 연도는 자동으로 데이터 전체 기간(모든 연도)을 대상으로 비교합니다. '
        '아래에서 <b>월</b>과 <b>일</b>만 선택해주세요.</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        start_month = st.selectbox("시작 월", list(range(1, 13)), index=6, key="sm")
    with col2:
        start_day_max = calendar.monthrange(2024, start_month)[1]
        start_day = st.selectbox("시작 일", list(range(1, start_day_max + 1)), index=14, key="sd")
    with col3:
        end_month = st.selectbox("종료 월", list(range(1, 13)), index=7, key="em")
    with col4:
        end_day_max = calendar.monthrange(2024, end_month)[1]
        end_day = st.selectbox("종료 일", list(range(1, end_day_max + 1)), index=14, key="ed")

    st.markdown('</div>', unsafe_allow_html=True)

    start_md = f"{start_month:02d}-{start_day:02d}"
    end_md = f"{end_month:02d}-{end_day:02d}"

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
        emoji = get_weather_emoji(hottest_temp)

        st.divider()
        m1, m2, m3 = st.columns(3)
        m1.metric(label="🔥 가장 더웠던 해", value=f"{hottest_year}년", delta=f"{hottest_temp} ℃")
        m2.metric(label="❄️ 가장 덜 더웠던 해", value=f"{coldest_year}년", delta=f"{coldest_temp} ℃", delta_color="inverse")
        m3.metric(label="📈 전체 평균 기온", value=f"{overall_avg} ℃")

        st.markdown(
            f'<div class="highlight-box">{emoji} <b>{hottest_year}년</b>이 '
            f'{start_md} ~ {end_md} 기간 동안 평균 <b>{hottest_temp}℃</b>로 가장 더웠습니다! '
            f'(총 {len(yearly_avg)}개 연도 비교)</div>',
            unsafe_allow_html=True
        )

        tab1, tab2, tab3 = st.tabs(["📊 그래프 보기", "🏆 더위 랭킹 Top 5", "🔍 상세 데이터"])

        chart_df = yearly_avg.set_index("연도")[[temp_col]]

        with tab1:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.subheader(f"연도별 평균 기온 ({start_md} ~ {end_md})")
            st.bar_chart(chart_df, color="#e67e22", height=420)
            st.caption(f"🔎 그래프에서 가장 높은 막대가 **{hottest_year}년**입니다.")
            st.markdown('</div>', unsafe_allow_html=True)

            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.subheader("연도별 기온 변화 추이")
            st.line_chart(chart_df, color="#c0392b", height=350)
            st.markdown('</div>', unsafe_allow_html=True)

        with tab2:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.subheader("역대 무더위 순위")

            top5 = yearly_avg.sort_values(temp_col, ascending=False).head(5).reset_index(drop=True)

            for i, row in top5.iterrows():
                year = int(row["연도"])
                temp = round(row[temp_col], 2)
                emo = get_weather_emoji(temp)
                rc1, rc2, rc3 = st.columns([1, 3, 2])
                with rc1:
                    st.markdown(f'<span class="rank-badge">{i+1}</span>', unsafe_allow_html=True)
                with rc2:
                    st.write(f"**{year}년**")
                with rc3:
                    st.write(f"{temp} ℃ {emo}")
                st.progress(min(temp / 40, 1.0))

            st.markdown('</div>', unsafe_allow_html=True)

        with tab3:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.subheader("연도별 상세 데이터")

            display_df = yearly_avg.rename(columns={temp_col: f"{temp_col}(℃)"}).round(2)

            def highlight_hottest(row):
                if int(row["연도"]) == hottest_year:
                    return ["background-color: #fadbd8"] * len(row)
                return [""] * len(row)

            st.dataframe(
                display_df.style.apply(highlight_hottest, axis=1),
                use_container_width=True,
                height=420
            )
            st.caption("🔴 빨간색으로 강조된 행이 가장 더웠던 해입니다.")
            st.markdown('</div>', unsafe_allow_html=True)

    else:
        st.warning("선택한 기간에 해당하는 데이터가 없습니다.")

except Exception as e:
    st.error(f"데이터를 읽는 중 오류가 발생했습니다: {e}")
