import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta, time

# --- 1. 页面配置与风格设计 (都市时尚灵性主义) ---
st.set_page_config(page_title="妙岛SLEEP", page_icon="🌙", layout="wide")

# 自定义CSS样式
st.markdown("""
<style>
    /* 全局背景与字体颜色 */
    .stApp {
        background-color: #0B1026;
        color: #E0E0E0;
    }
    /* 标题样式 */
    h1, h2, h3 {
        color: #D4AF37 !important; /* 香槟金 */
        font-family: 'Times New Roman', serif;
    }
    /* 输入框样式调整 */
    .stDateInput, .stTimeInput, .stNumberInput, .stTextInput {
        color: white;
    }
    /* 侧边栏背景 */
    section[data-testid="stSidebar"] {
        background-color: #151B33;
    }
    /* 按钮样式 */
    .stButton>button {
        color: #0B1026;
        background-color: #00D2BE; /* 极光绿 */
        border-radius: 20px;
        border: none;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# --- 2. 标题区 ---
st.title("🌙 妙岛 SLEEP")
st.markdown("*记录星辰轨迹，重获都市灵性。Land on your subconscious island.*")
st.markdown("---")

# --- 3. 数据初始化 ---
if 'sleep_data' not in st.session_state:
    st.session_state.sleep_data = pd.DataFrame(columns=[
        '日期', '名字', 
        '睡眠效率(%)', '总躺床时间(h)', '总睡眠时长(h)', '无效睡眠时长(h)',
        '睡眠质量', '日间精力', 
        '咖啡因', '运动', '冥想', '小休'
    ])

# --- 4. 侧边栏：日志录入 (收集星尘) ---
with st.sidebar:
    st.header("📝 收集星尘 (Log)")
    
    # 第一块：基础信息
    name = st.text_input("名字 (Name)", "Islander")
    log_date = st.date_input("记录日期", datetime.now())
    
    st.subheader("I. 睡眠时空 (Sleep Space)")
    # 时间输入
    t_landing = st.time_input("降落时间 (准备睡觉)", time(22, 30))
    t_bed = st.time_input("躺床时间 (入被窝)", time(23, 0))
    t_asleep = st.time_input("睡着时间 (失去意识)", time(23, 20))
    t_wake = st.time_input("醒来时间 (意识恢复)", time(7, 0))
    t_out = st.time_input("离床时间 (离开卧室)", time(7, 15))
    
    col_wake1, col_wake2 = st.columns(2)
    wake_count = col_wake1.number_input("夜醒次数", min_value=0, value=0)
    wake_duration_min = col_wake2.number_input("夜醒总时长(分)", min_value=0, value=0)

    # 第二块：日间行为
    st.subheader("II. 日间修行 (Daytime)")
    caffeine = st.text_input("C - 咖啡/茶 (时间&数量)", "无")
    exercise = st.text_input("E - 运动 (项目&时间)", "无")
    meditation = st.number_input("M - 冥想时长 (分钟)", min_value=0, value=0)
    rest = st.number_input("R - 小休时长 (分钟)", min_value=0, value=0)

    # 第三块：主观感受
    st.subheader("III. 能量共振 (Energy)")
    quality = st.slider("睡眠质量 (1-10)", 1, 10, 7)
    energy = st.slider("日间精力 (1-10)", 1, 10, 7)

    # 计算按钮
    if st.button("生成睡眠水晶 (Submit)"):
        # --- 计算逻辑 ---
        def time_diff_hours(t_start, t_end):
            # 将time对象转为datetime以便计算跨天
            d1 = datetime.combine(datetime.today(), t_start)
            d2 = datetime.combine(datetime.today(), t_end)
            if d2 < d1:
                d2 += timedelta(days=1)
            diff = d2 - d1
            return diff.total_seconds() / 3600

        # 1. 总躺床时间 (TIB) = 离床 - 躺床
        tib = time_diff_hours(t_bed, t_out)
        
        # 2. 睡眠窗口 = 醒来 - 睡着
        sleep_window = time_diff_hours(t_asleep, t_wake)
        
        # 3. 总睡眠时长 (TST) = 睡眠窗口 - 夜醒时长
        tst = sleep_window - (wake_duration_min / 60)
        
        # 4. 无效睡眠时长 = TIB - TST
        invalid_sleep = tib - tst
        
        # 5. 睡眠效率
        efficiency = (tst / tib) * 100 if tib > 0 else 0
        
        # 保存数据
        new_entry = {
            '日期': log_date,
            '名字': name,
            '睡眠效率(%)': round(efficiency, 1),
            '总躺床时间(h)': round(tib, 2),
            '总睡眠时长(h)': round(tst, 2),
            '无效睡眠时长(h)': round(invalid_sleep, 2),
            '睡眠质量': quality,
            '日间精力': energy,
            '咖啡因': caffeine,
            '运动': exercise,
            '冥想': meditation,
            '小休': rest
        }
        
        # 添加到 DataFrame
        st.session_state.sleep_data = pd.concat([st.session_state.sleep_data, pd.DataFrame([new_entry])], ignore_index=True)
        st.success("今日数据已封存。")

# --- 5. 主面板：数据展示与分享 ---

# 展示最近一次计算结果
if not st.session_state.sleep_data.empty:
    latest = st.session_state.sleep_data.iloc[-1]
    
    st.subheader(f"🔮 {latest['日期']} 睡眠结晶")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("睡眠效率 (SE)", f"{latest['睡眠效率(%)']}%", delta_color="normal")
    with col2:
        st.metric("真实睡眠 (TST)", f"{latest['总睡眠时长(h)']} h")
    with col3:
        st.metric("无效消耗", f"{latest['无效睡眠时长(h)']} h", delta_color="inverse")
    with col4:
        st.metric("日间精力", f"{latest['日间精力']}/10")
    
    st.info(f"💡 你的床上有 {latest['无效睡眠时长(h)']} 小时是用来'等待'而非'睡眠'的。")

    st.markdown("---")
    
    # 图表分析区
    st.subheader("📈 月度灵性曲线 (Monthly Trends)")
    
    df = st.session_state.sleep_data.sort_values(by='日期')
    
    # 1. 睡眠效率曲线
    fig_eff = px.line(df, x='日期', y='睡眠效率(%)', title='睡眠效率流动 (Target: >85%)', markers=True)
    fig_eff.add_hline(y=85, line_dash="dash", line_color="#00D2BE", annotation_text="优良线")
    fig_eff.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color="#E0E0E0")
    fig_eff.update_traces(line_color='#D4AF37', line_width=3)
    st.plotly_chart(fig_eff, use_container_width=True)
    
    # 2. 质量与精力双曲线
    fig_qe = go.Figure()
    fig_qe.add_trace(go.Scatter(x=df['日期'], y=df['睡眠质量'], mode='lines+markers', name='睡眠质量', line=dict(color='#9B59B6')))
    fig_qe.add_trace(go.Scatter(x=df['日期'], y=df['日间精力'], mode='lines+markers', name='日间精力', line=dict(color='#E74C3C')))
    fig_qe.update_layout(title="身心能量共振图", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color="#E0E0E0")
    st.plotly_chart(fig_qe, use_container_width=True)

    # --- 6. 数据保存与分享 ---
    st.markdown("---")
    st.subheader("📤 分享与存档")
    
    # 下载CSV
    csv = df.to_csv(index=False).encode('utf-8-sig')
    st.download_button(
        label="下载全月睡眠日志 (CSV)",
        data=csv,
        file_name='WonderIsland_SleepLog.csv',
        mime='text/csv',
    )
    
    st.caption("提示：您可以直接截图上方图表，分享至社交媒体展示您的都市修行成果。")

else:
    st.info("👈 请在左侧侧边栏录入您的第一次睡眠“降落”数据。")