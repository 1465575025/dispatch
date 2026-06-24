import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="煤电机组减污降碳协同调度可视化系统",
    layout="wide"
)

st.title("煤电机组减污降碳协同调度可视化系统")

st.markdown(
    """
    本系统用于演示煤电机组发电出力、污染物排放、碳排放与环境成本之间的关系，
    并通过可视化方式展示减污降碳协同调度结果。
    """
)

# -------------------------
# 1. 侧边栏参数
# -------------------------
st.sidebar.header("演示参数")

scenario = st.sidebar.selectbox(
    "运行场景",
    ["普通工作日", "高负荷日", "低风电日", "低碳优先调度"]
)

carbon_price = st.sidebar.slider(
    "碳价（元/吨CO₂）",
    min_value=20,
    max_value=200,
    value=80,
    step=10
)

env_weight = st.sidebar.slider(
    "环境成本权重",
    min_value=0.5,
    max_value=3.0,
    value=1.0,
    step=0.1
)

# -------------------------
# 2. 生成演示数据
# 正式项目中这里应替换为真实 DCS、CEMS、碳排放、调度数据
# -------------------------
np.random.seed(42)
hours = pd.date_range("2026-05-25 00:00:00", periods=24, freq="h")

base_load = 380 + 80 * np.sin((np.arange(24) - 7) / 24 * 2 * np.pi)
load = base_load + np.random.normal(0, 10, 24)

wind = 90 + 40 * np.sin((np.arange(24) + 3) / 24 * 2 * np.pi)
hydro = np.full(24, 50)

if scenario == "高负荷日":
    load = load * 1.15
elif scenario == "低风电日":
    wind = wind * 0.45
elif scenario == "低碳优先调度":
    wind = wind * 1.2
    hydro = hydro * 1.1

# 简化调度逻辑：优先用风电、水电，剩余由火电承担
thermal = np.maximum(load - wind - hydro, 80)

# 简化排放系数
carbon_ton = thermal * 0.82
nox_ton = thermal * 0.0012
so2_ton = thermal * 0.0007

# 简化成本计算
carbon_cost = carbon_ton * carbon_price
pollution_cost = (nox_ton * 5000 + so2_ton * 4000) * env_weight
dispatch_cost = thermal * 260 + hydro * 90 + wind * 40
total_env_cost = carbon_cost + pollution_cost

df = pd.DataFrame({
    "时间": hours,
    "负荷_MW": load,
    "风电_MW": wind,
    "水电_MW": hydro,
    "火电_MW": thermal,
    "碳排放_吨": carbon_ton,
    "NOx排放_吨": nox_ton,
    "SO2排放_吨": so2_ton,
    "碳成本_元": carbon_cost,
    "污染物环境成本_元": pollution_cost,
    "总环境成本_元": total_env_cost,
    "调度成本_元": dispatch_cost
})

# -------------------------
# 3. 指标卡片
# -------------------------
col1, col2, col3, col4 = st.columns(4)

col1.metric("总负荷电量", f"{df['负荷_MW'].sum():.1f} MWh")
col2.metric("火电发电量", f"{df['火电_MW'].sum():.1f} MWh")
col3.metric("碳排放总量", f"{df['碳排放_吨'].sum():.1f} 吨")
col4.metric("综合环境成本", f"{df['总环境成本_元'].sum():,.0f} 元")

# -------------------------
# 4. 可视化图表
# -------------------------
st.subheader("发电负荷与电源出力曲线")

chart_df = df.set_index("时间")[["负荷_MW", "风电_MW", "水电_MW", "火电_MW"]]
st.line_chart(chart_df)

st.subheader("污染物与碳排放曲线")

emission_df = df.set_index("时间")[["碳排放_吨", "NOx排放_吨", "SO2排放_吨"]]
st.line_chart(emission_df)

st.subheader("环境成本变化")

cost_df = df.set_index("时间")[["碳成本_元", "污染物环境成本_元", "总环境成本_元"]]
st.line_chart(cost_df)

st.subheader("调度明细数据")
st.dataframe(df, use_container_width=True)

# -------------------------
# 5. 项目说明
# -------------------------
st.info(
    """
    当前版本为演示型可视化系统。正式项目中，可将模拟数据替换为煤电机组 DCS 运行数据、
    CEMS 污染物在线监测数据、碳排放数据和电力调度结果数据。
    """
)