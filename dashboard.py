import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# 페이지 설정
st.set_page_config(
    page_title="판매 및 고객 대시보드",
    page_icon="📊",
    layout="wide"
)

# 데이터 로드
@st.cache_data
def load_data():
    customer_df = pd.read_csv('customer_data_csv.csv')
    sales_df = pd.read_csv('sales_data_csv_file.csv')

    # 날짜 컬럼 변환
    customer_df['join_date'] = pd.to_datetime(customer_df['join_date'])
    customer_df['last_purchase_date'] = pd.to_datetime(customer_df['last_purchase_date'])
    sales_df['date'] = pd.to_datetime(sales_df['date'])

    return customer_df, sales_df

customer_df, sales_df = load_data()

# 제목
st.title("📊 판매 및 고객 분석 대시보드")

# 사이드바 필터
st.sidebar.header("필터")

# 날짜 필터
date_range = st.sidebar.date_input(
    "날짜 범위 선택",
    value=(sales_df['date'].min(), sales_df['date'].max()),
    min_value=sales_df['date'].min(),
    max_value=sales_df['date'].max()
)

# 지역 필터
regions = ['전체'] + sorted(customer_df['region'].unique().tolist())
selected_region = st.sidebar.selectbox("지역", regions)

# 등급 필터
segments = ['전체'] + sorted(customer_df['segment'].unique().tolist())
selected_segment = st.sidebar.selectbox("고객 등급", segments)

# 필터 적용
if len(date_range) == 2:
    filtered_sales = sales_df[
        (sales_df['date'] >= pd.Timestamp(date_range[0])) &
        (sales_df['date'] <= pd.Timestamp(date_range[1]))
    ]
else:
    filtered_sales = sales_df

if selected_region != '전체':
    filtered_sales = filtered_sales[filtered_sales['region'] == selected_region]
    filtered_customer = customer_df[customer_df['region'] == selected_region]
else:
    filtered_customer = customer_df

if selected_segment != '전체':
    filtered_customer = filtered_customer[filtered_customer['segment'] == selected_segment]
    filtered_sales = filtered_sales[filtered_sales['customer_id'].isin(filtered_customer['customer_id'])]

# KPI 메트릭
st.header("주요 지표")
col1, col2, col3, col4 = st.columns(4)

with col1:
    total_sales = filtered_sales['total'].sum()
    st.metric("총 매출", f"₩{total_sales:,.0f}")

with col2:
    avg_transaction = filtered_sales['total'].mean()
    st.metric("평균 거래액", f"₩{avg_transaction:,.0f}")

with col3:
    total_customers = filtered_customer['customer_id'].nunique()
    st.metric("총 고객 수", f"{total_customers:,}명")

with col4:
    avg_satisfaction = filtered_customer['satisfaction'].mean()
    st.metric("평균 만족도", f"{avg_satisfaction:.1f}/10")

st.divider()

# 매출 분석 섹션
st.header("📈 매출 분석")

col1, col2 = st.columns(2)

with col1:
    # 일별 매출 추이
    daily_sales = filtered_sales.groupby('date')['total'].sum().reset_index()
    fig_daily_sales = px.line(
        daily_sales,
        x='date',
        y='total',
        title='일별 매출 추이',
        labels={'date': '날짜', 'total': '매출 (원)'}
    )
    fig_daily_sales.update_traces(line_color='#1f77b4', line_width=2)
    st.plotly_chart(fig_daily_sales, use_container_width=True)

with col2:
    # 카테고리별 매출
    category_sales = filtered_sales.groupby('category')['total'].sum().reset_index()
    fig_category = px.pie(
        category_sales,
        values='total',
        names='category',
        title='카테고리별 매출 비중',
        hole=0.4
    )
    st.plotly_chart(fig_category, use_container_width=True)

col3, col4 = st.columns(2)

with col3:
    # 지역별 매출
    region_sales = filtered_sales.groupby('region')['total'].sum().reset_index().sort_values('total', ascending=True)
    fig_region = px.bar(
        region_sales,
        x='total',
        y='region',
        orientation='h',
        title='지역별 매출',
        labels={'total': '매출 (원)', 'region': '지역'}
    )
    st.plotly_chart(fig_region, use_container_width=True)

with col4:
    # 결제 방법별 매출
    payment_sales = filtered_sales.groupby('payment')['total'].sum().reset_index()
    fig_payment = px.bar(
        payment_sales,
        x='payment',
        y='total',
        title='결제 방법별 매출',
        labels={'payment': '결제 방법', 'total': '매출 (원)'}
    )
    st.plotly_chart(fig_payment, use_container_width=True)

st.divider()

# 고객 분석 섹션
st.header("👥 고객 분석")

col1, col2 = st.columns(2)

with col1:
    # 고객 등급별 분포
    segment_counts = filtered_customer['segment'].value_counts().reset_index()
    segment_counts.columns = ['segment', 'count']
    fig_segment = px.bar(
        segment_counts,
        x='segment',
        y='count',
        title='고객 등급별 분포',
        labels={'segment': '등급', 'count': '고객 수'},
        color='count',
        color_continuous_scale='Blues'
    )
    st.plotly_chart(fig_segment, use_container_width=True)

with col2:
    # 성별 분포
    gender_counts = filtered_customer['gender'].value_counts().reset_index()
    gender_counts.columns = ['gender', 'count']
    fig_gender = px.pie(
        gender_counts,
        values='count',
        names='gender',
        title='성별 분포',
        color_discrete_sequence=['#FF6B6B', '#4ECDC4']
    )
    st.plotly_chart(fig_gender, use_container_width=True)

col3, col4 = st.columns(2)

with col3:
    # 연령대별 분포
    age_bins = [0, 25, 30, 35, 40, 100]
    age_labels = ['~25세', '26-30세', '31-35세', '36-40세', '41세~']
    filtered_customer['age_group'] = pd.cut(filtered_customer['age'], bins=age_bins, labels=age_labels)
    age_dist = filtered_customer['age_group'].value_counts().reset_index()
    age_dist.columns = ['age_group', 'count']
    fig_age = px.bar(
        age_dist,
        x='age_group',
        y='count',
        title='연령대별 고객 분포',
        labels={'age_group': '연령대', 'count': '고객 수'}
    )
    st.plotly_chart(fig_age, use_container_width=True)

with col4:
    # 만족도 분포
    satisfaction_dist = filtered_customer['satisfaction'].value_counts().sort_index().reset_index()
    satisfaction_dist.columns = ['satisfaction', 'count']
    fig_satisfaction = px.bar(
        satisfaction_dist,
        x='satisfaction',
        y='count',
        title='고객 만족도 분포',
        labels={'satisfaction': '만족도', 'count': '고객 수'},
        color='satisfaction',
        color_continuous_scale='RdYlGn'
    )
    st.plotly_chart(fig_satisfaction, use_container_width=True)

st.divider()

# 상품 분석 섹션
st.header("🛍️ 상품 분석")

col1, col2 = st.columns(2)

with col1:
    # 인기 상품 TOP 10
    top_products = filtered_sales.groupby('product_name').agg({
        'quantity': 'sum',
        'total': 'sum'
    }).reset_index().sort_values('total', ascending=False).head(10)

    fig_top_products = px.bar(
        top_products,
        x='total',
        y='product_name',
        orientation='h',
        title='인기 상품 TOP 10 (매출 기준)',
        labels={'total': '매출 (원)', 'product_name': '상품명'}
    )
    st.plotly_chart(fig_top_products, use_container_width=True)

with col2:
    # 카테고리별 판매량
    category_quantity = filtered_sales.groupby('category')['quantity'].sum().reset_index()
    fig_category_qty = px.bar(
        category_quantity,
        x='category',
        y='quantity',
        title='카테고리별 판매량',
        labels={'category': '카테고리', 'quantity': '판매량'}
    )
    st.plotly_chart(fig_category_qty, use_container_width=True)

st.divider()

# 데이터 테이블
st.header("📋 데이터 상세보기")

tab1, tab2 = st.tabs(["판매 데이터", "고객 데이터"])

with tab1:
    st.subheader("판매 데이터")
    st.dataframe(
        filtered_sales.sort_values('date', ascending=False),
        use_container_width=True,
        hide_index=True
    )

    # 다운로드 버튼
    csv_sales = filtered_sales.to_csv(index=False).encode('utf-8-sig')
    st.download_button(
        label="판매 데이터 다운로드 (CSV)",
        data=csv_sales,
        file_name=f"sales_data_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv"
    )

with tab2:
    st.subheader("고객 데이터")
    st.dataframe(
        filtered_customer.sort_values('total_purchase', ascending=False),
        use_container_width=True,
        hide_index=True
    )

    # 다운로드 버튼
    csv_customer = filtered_customer.to_csv(index=False).encode('utf-8-sig')
    st.download_button(
        label="고객 데이터 다운로드 (CSV)",
        data=csv_customer,
        file_name=f"customer_data_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv"
    )

# 푸터
st.divider()
st.caption("© 2024 판매 및 고객 분석 대시보드")
