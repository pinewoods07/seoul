import streamlit as st
import pandas as pd
import datetime

# 페이지 기본 설정
st.set_page_config(page_title="서울시 기온 분석", page_icon="☀️", layout="centered")

st.title("☀️ 서울시 가장 더웠던 해 찾기")
st.caption("비교하고 싶은 월·일을 선택하면, 역대 해당 기간 동안 가장 더웠던 연도를 분석합니다.")

# 데이터 로드 및 전처리
@st.cache_data
def load_data():
    try:
        df = pd.read_csv("seoul.csv", encoding="utf-8-sig")
    except UnicodeDecodeError:
        df = pd.read_csv("seoul.csv", encoding="cp949")
    
    # 컬럼명 공백 제거
    df.columns = df.columns.str.strip()
    
    # 날짜 컬럼 감지
    date_col = [col for col in df.columns if "날짜" in col or "date" in col.lower()][0]
    
    # [수정] 탭(\t) 및 공백 제거 후 빈 값 처리
    df[date_col] = df[date_col].astype(str).str.strip()
    df = df[df[date_col] != ""]
    
    # [수정] errors='coerce'를 추가하여 이상치/빈 문자열을 NaT로 처리 후 삭제
    df["날짜_dt"] = pd.to_datetime(df[date_col], errors="coerce")
    df = df.dropna(subset=["날짜_dt"])
    
    df["연도"] = df["날짜_dt"].dt.year
    df["월일"] = df["날짜_dt"].dt.strftime("%m-%d")
    
    # 기온 컬럼 자동 감지 (최고기온 우선, 없으면 평균기온)
    temp_cols = [col for col in df.columns if "최고기온" in col]
    if not temp_cols:
        temp_cols = [col for col in df.columns if "평균기온" in col]
    
    temp_col = temp_cols[0]
    df[temp_col] = pd.to_numeric(df[temp_col], errors="coerce")
    
    return df, temp_col

try:
    df, temp_col = load_data()

    # UI: 기간 선택 (월-일 기준)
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

    start_md = start_date.strftime("%m-%d")
    end_md = end_date.strftime("%m-%d")

    # 월-일 범주 필터링
    if start_md <= end_md:
        filtered_df = df[(df["월일"] >= start_md) & (df["월일"] <= end_md)]
    else:
        filtered_df = df[(df["월일"] >= start_md) | (df["월일"] <= end_md)]

    # 연도별 평균 계산
    yearly_avg = filtered_df.groupby("연도")[temp_col].mean().reset_index()
    yearly_avg = yearly_avg.dropna()

    if not yearly_avg.empty:
        # 가장 더웠던 해 추출
        hottest_row = yearly_avg.loc[yearly_avg[temp_col].idxmax()]
        hottest_year = int(hottest_row["연도"])
        hottest_temp = round(hottest_row[temp_col], 2)

        # 핵심 정보 강조 (Metric 카운터)
        st.divider()
        m1, m2 = st.columns(2)
        m1.metric(label="🔥 가장 더웠던 해", value=f"{hottest_year}년")
        m2.metric(label=f"해당 기간 평균 {temp_col}", value=f"{hottest_temp} ℃")

        # 별도 설치 없는 Streamlit 내장 차트 시각화
        st.subheader(f"📊 연도별 해당 기간({start_md} ~ {end_md}) 평균 기온")
        
        # 차트용 데이터 정렬
        chart_df = yearly_avg.set_index("연도")
        st.bar_chart(chart_df[temp_col])
        
    else:
        st.warning("선택한 기간에 해당하는 데이터가 없습니다.")

except Exception as e:
    st.error(f"데이터를 읽는 중 오류가 발생했습니다: {e}")
