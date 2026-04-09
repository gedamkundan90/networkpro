import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time

# --- 1. PAGE CONFIG ---
st.set_page_config(page_title="NetworkXplorer Pro", layout="wide")

# --- 2. SPLASH SCREEN (3 SECONDS) ---
if 'splash_done' not in st.session_state:
    placeholder = st.empty()
    with placeholder.container():
        st.markdown("""
            <style>
            .splash-container {
                display: flex; justify-content: center; align-items: center;
                height: 100vh; width: 100%; position: fixed;
                top: 0; left: 0; 
                background: radial-gradient(circle at center, #1e3a8a 0%, #020617 100%);
                z-index: 9999; flex-direction: column;
            }
            .rich-box {
                padding: 80px; background: rgba(255, 255, 255, 0.02);
                border: 1px solid rgba(56, 189, 248, 0.4); border-radius: 50px;
                backdrop-filter: blur(25px); text-align: center;
                box-shadow: 0 30px 60px rgba(0,0,0,0.7);
            }
            .project-title {
                font-size: 85px; background: linear-gradient(to right, #60a5fa, #38bdf8, #ffffff);
                -webkit-background-clip: text; -webkit-text-fill-color: transparent;
                font-family: 'Segoe UI', sans-serif; font-weight: 900;
                letter-spacing: -2px; margin: 0;
            }
            .loader-bar {
                width: 300px; height: 3px; background: rgba(56, 189, 248, 0.1);
                margin: 40px auto; position: relative; overflow: hidden;
            }
            .loader-progress {
                width: 100%; height: 100%; background: #38bdf8;
                position: absolute; left: -100%; animation: load 3s linear;
            }
            @keyframes load { 0% { left: -100%; } 100% { left: 0%; } }
            </style>
            <div class="splash-container">
                <div class="rich-box">
                    <h1 class="project-title">NetworkXplorer</h1>
                    <p style='color: #94a3b8; letter-spacing: 8px; font-size: 16px; margin-top: 10px;'>INTELLIGENCE COMMAND INITIALIZED</p>
                    <div class="loader-bar"><div class="loader-progress"></div></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
        time.sleep(4)
    placeholder.empty()
    st.session_state.splash_done = True

# --- 3. BLUEPRINT UI STYLING ---
st.markdown("""
    <style>
    header {visibility: hidden;}
    footer {visibility: hidden;}
    .stApp { background: #020617; color: #f8fafc; }
    div[data-testid="column"] {
        background: rgba(30, 41, 59, 0.5); padding: 30px;
        border-radius: 20px; border: 1px solid rgba(56, 189, 248, 0.1);
        backdrop-filter: blur(10px); box-shadow: 0 4px 20px rgba(0,0,0,0.4);
        margin-bottom: 20px;
    }
    .stTabs [data-baseweb="tab-list"] { gap: 15px; justify-content: center; }
    .stTabs [data-baseweb="tab"] {
        background: rgba(255, 255, 255, 0.03); color: #94a3b8 !important;
        border-radius: 12px; padding: 10px 25px; font-weight: 600;
        border: 1px solid rgba(255, 255, 255, 0.05);
    }
    .stTabs [aria-selected="true"] {
        background: #38bdf8 !important; color: #020617 !important;
        box-shadow: 0 0 15px rgba(56, 189, 248, 0.4);
    }
    h1 { color: #38bdf8 !important; font-weight: 800; text-align: center; }
    h3 { color: #60a5fa !important; font-weight: 700; border-left: 4px solid #38bdf8; padding-left: 15px; }
    </style>
    """, unsafe_allow_html=True)

st.markdown("<h1>NetworkXplorer</h1>", unsafe_allow_html=True)

# --- 4. CORE DATA LOGIC ---
FILE_NAME = "samiksha_dataset.xlsx"
try:
    xl = pd.ExcelFile(FILE_NAME)
    sheets = [s for s in xl.sheet_names if not s.startswith("Sheet")]
    tabs = st.tabs(sheets)
    BLUE_PALETTE = ['#00d2ff', '#3a7bd5', '#1e3a8a', '#60a5fa', '#38bdf8']
    DARK_THEME = "plotly_dark"

    for i, name in enumerate(sheets):
        with tabs[i]:
            df = pd.read_excel(FILE_NAME, sheet_name=name)
            if df.empty: continue
            cols = df.columns.tolist()

            # --- SHEET 1: 5G STRATEGIC ANALYSIS ---
            if i == 0:
                st.markdown("### 5G Strategic Analysis and Performance")
                c1, c2 = st.columns(2)
                net_col = next((c for c in cols if "Network" in c), None)
                dt_col = next((c for c in cols if "Downtime" in c), df.select_dtypes(include='number').columns[0])
                res_col = next((c for c in cols if "Resolved" in c or "Status" in c), "Status")
                reason_col = next((c for c in cols if "Reason" in c or "Cause" in c), cols[0])
                city_col = "City" if "City" in cols else cols[0]

                if net_col:
                    df_5g = df[df[net_col].astype(str).str.contains('5G', case=False, na=False)]
                    with c1:
                        top_5 = df_5g.sort_values(by=dt_col, ascending=False).head(5)
                        fig = px.bar(top_5, x=city_col, y=dt_col, title="Top 5 Cities: 5G Load", 
                                     template=DARK_THEME, color_discrete_sequence=['#38bdf8'],
                                     labels={city_col: "Location Name", dt_col: "Downtime (Minutes)"})
                        st.plotly_chart(fig, use_container_width=True)
                    with c2:
                        # REPLACED: Updated to show Issues vs Resolution Status volume
                        fig = px.histogram(df_5g, x=reason_col, color=res_col, barmode="group",
                                         title="Infrastructure Issues and Resolution Status",
                                         template=DARK_THEME,
                                         color_discrete_sequence=['#38bdf8', '#1e3a8a'],
                                         labels={reason_col: "Issue Category", "count": "Number of Issues", res_col: "Current Status"})
                        fig.update_layout(yaxis_title="Total Issues Count")
                        st.plotly_chart(fig, use_container_width=True)

            # --- SHEET 2: COMPLAINTS ---
            elif i == 1:
                st.markdown("### Priority Complaints and Resolution Status")
                c1, c2 = st.columns(2)
                issue_col = next((c for c in cols if any(k in c.lower() for k in ["issue", "complaint", "type"])), cols[0])
                date_col = next((c for c in cols if "Date" in c), "Date")
                hour_col = next((c for c in cols if "Hour" in c or "Duration" in c), "Hours")
                dt_col_s2 = next((c for c in cols if "Downtime" in c), df.select_dtypes(include='number').columns[0])
                
                with c1:
                    if hour_col in df.columns:
                        avg_res = df.groupby(issue_col)[hour_col].mean().reset_index()
                        fig = px.bar(avg_res, x=issue_col, y=hour_col, title="Avg Resolution Hours", 
                                     template=DARK_THEME, color_discrete_sequence=['#38bdf8'],
                                     labels={issue_col: "Issue Category", hour_col: "Resolution Time (Hours)"})
                        st.plotly_chart(fig, use_container_width=True)
                with c2:
                    if date_col in df.columns:
                        df[date_col] = pd.to_datetime(df[date_col])
                        fig = px.scatter(df, x=date_col, y=dt_col_s2, color=issue_col,
                                         title="Temporal Downtime Impact Scale", 
                                         template=DARK_THEME, color_discrete_sequence=BLUE_PALETTE,
                                         labels={date_col: "Logging Date", dt_col_s2: "Downtime (Minutes)", issue_col: "Issue Type"})
                        fig.update_yaxes(showgrid=True, nticks=10)
                        st.plotly_chart(fig, use_container_width=True)

            # --- SHEET 3: CORRELATION ---
            elif i == 2:
                st.markdown("### Stability vs Velocity Correlation Matrix")
                c1, c2 = st.columns(2)
                d_col = next((c for c in cols if "Downtime" in c), "Downtime")
                s_col = next((c for c in cols if "Speed" in c), "Speed")
                city_col_s3 = "City" if "City" in cols else cols[0]

                if d_col in df.columns and s_col in df.columns:
                    with c1:
                        fig = px.scatter(df, x=d_col, y=s_col, color=city_col_s3, size=s_col, 
                                         title="Downtime vs Speed Correlation", template=DARK_THEME,
                                         labels={d_col: "Total Downtime (Min)", s_col: "Network Speed (Mbps)"})
                        st.plotly_chart(fig, use_container_width=True)
                    with c2:
                        fig = px.bar(df, x=city_col_s3, y=[d_col, s_col], barmode="group", 
                                     template=DARK_THEME, color_discrete_sequence=['#38bdf8', '#00d2ff'],
                                     labels={city_col_s3: "Regional Sector", "value": "Metric Volume", "variable": "Data Type"})
                        st.plotly_chart(fig, use_container_width=True)

            # --- SHEET 4: TOWER INFO ---
            elif i == 3:
                st.markdown("### Infrastructure Growth and Tower Status")
                c1, c2 = st.columns(2)
                status_col = next((c for c in cols if "Status" in c), cols[0])
                with c1:
                    st.plotly_chart(px.pie(df, names=status_col, hole=0.6, title="Tower Operational Status", template=DARK_THEME, color_discrete_sequence=BLUE_PALETTE), use_container_width=True)
                with c2:
                    counts = df[status_col].value_counts().reset_index()
                    fig = go.Figure(go.Waterfall(
                        name="Towers", orientation="v", measure=["relative"] * len(counts),
                        x=counts.iloc[:, 0], y=counts.iloc[:, 1],
                        connector={"line":{"color":"#38bdf8"}}, increasing={"marker":{"color":"#38bdf8"}}, decreasing={"marker":{"color":"#1e3a8a"}}
                    ))
                    fig.update_layout(title="Status Cumulative Impact", template=DARK_THEME, xaxis_title="Operational Status", yaxis_title="Tower Frequency")
                    st.plotly_chart(fig, use_container_width=True)

            # --- SHEET 5: SERVICE STABILITY ---
            elif i == 4:
                st.markdown("### Performance Stability and Consistency Metrics")
                c1, c2 = st.columns(2)
                num_cols = df.select_dtypes(include='number').columns.tolist()
                main_metric = num_cols[0] if num_cols else cols[0]
                with c1:
                    fig = px.line(df, x=df.index, y=main_metric, title="Stability Trend", 
                                  template=DARK_THEME, line_shape="spline", color_discrete_sequence=['#38bdf8'],
                                  labels={"index": "Time Sequence", main_metric: "Reliability Score"})
                    st.plotly_chart(fig, use_container_width=True)
                with c2:
                    y_axis_s5 = num_cols[1] if len(num_cols) > 1 else main_metric
                    fig = px.scatter(df, x=main_metric, y=y_axis_s5, color="Network_Type" if "Network_Type" in cols else None, 
                                     title="Performance Clusters", template=DARK_THEME,
                                     labels={main_metric: "Primary Stability Index", y_axis_s5: "Network Speed (Mbps)"})
                    st.plotly_chart(fig, use_container_width=True)

            # --- SHEET 6: ENERGY ---
            elif i == 5:
                st.markdown("### Energy Consumption and Lifecycle")
                c1, c2 = st.columns(2)
                e_col_s6 = next((c for c in cols if "Energy" in c), df.select_dtypes(include='number').columns[0])
                city_col_s6 = "City" if "City" in cols else cols[0]
                with c1:
                    fig = px.area(df, x=df.index, y=e_col_s6, title="Energy Load Trend", 
                                  template=DARK_THEME, color_discrete_sequence=['#3a7bd5'],
                                  labels={"index": "Operating Sequence", e_col_s6: "Energy Load (kWh)"})
                    st.plotly_chart(fig, use_container_width=True)
                with c2:
                    city_energy = df.groupby(city_col_s6)[e_col_s6].mean().reset_index()
                    fig = px.bar(city_energy, x=city_col_s6, y=e_col_s6, title="Avg Energy by City", 
                                 template=DARK_THEME, color_discrete_sequence=['#00d2ff'],
                                 labels={city_col_s6: "Regional Location", e_col_s6: "Average Consumption (kWh)"})
                    st.plotly_chart(fig, use_container_width=True)

            # --- SHEET 7: WEATHER ---
            elif i == 6:
                st.markdown("### Climatic Factors and Environmental Impact")
                c1, c2 = st.columns(2)
                t_col_s7 = next((c for c in cols if "Temp" in c), df.select_dtypes(include='number').columns[0])
                w_col_s7 = next((c for c in cols if "Weather" in c or "Condition" in c), cols[0])
                with c1:
                    fig = px.line(df, x=df.index, y=t_col_s7, title="Temperature Trend", 
                                  template=DARK_THEME, color_discrete_sequence=['#00d2ff'],
                                  labels={"index": "Time Cycle", t_col_s7: "Ambient Temperature (°C)"})
                    st.plotly_chart(fig, use_container_width=True)
                with c2:
                    st.plotly_chart(px.pie(df, names=w_col_s7, title="Climatic Condition Share", template=DARK_THEME, color_discrete_sequence=BLUE_PALETTE), use_container_width=True)

except Exception as e:
    st.error(f"Intelligence Command System Error: {e}")