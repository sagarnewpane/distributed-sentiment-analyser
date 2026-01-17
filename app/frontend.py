import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
import time

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="News Sentiment Analyser", page_icon="", layout="centered")

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@300;400;600&display=swap');
    
    html, body, [class*="css"] { font-family: 'IBM Plex Sans', sans-serif; color: #1a202c; }
    
    /* Clean, soft containers */
    .stAlert { border-radius: 8px; border: none; background-color: #f7fafc; }
    
    /* Input and button refinement */
    .stTextInput input { border-radius: 4px; border: 1px solid #e2e8f0; }
    button[kind="primary"] { background-color: #2d3748 !important; border: none; }
    
    /* Professional metric styling */
    div[data-testid="stMetricValue"] { font-size: 24px; font-weight: 600; color: #2d3748; }
    </style>
    """, unsafe_allow_html=True)

# --- HEADER ---
st.title("News Sentiment Analyser")
st.markdown("<p style='color: #718096; margin-top: -15px;'>High-fidelity text analysis for digital journalism.</p>", unsafe_allow_html=True)
st.write("")

# --- TABS ---
tab_app, tab_history = st.tabs(["Analyze", "Audit Trail"])

with tab_app:
    # URL Input Field
    url_input = st.text_input("Source URL", placeholder="https://example.com/article-slug", label_visibility="collapsed")
    
    if st.button("Process Content", type="primary", use_container_width=True):
        if url_input:
            with st.status("Fetching source data...", expanded=False) as status:
                try:
                    # 1. Dispatch Task
                    response = requests.post(f"{API_URL}/analyze", json={"url": url_input})
                    task_id = response.json().get("task_id")
                    
                    # 2. Monitor Progress
                    while True:
                        res_data = requests.get(f"{API_URL}/result/{task_id}").json()
                        if res_data['status'] in ["SUCCESS", "COMPLETED"]:
                            data = res_data['data']
                            status.update(label="Analysis complete", state="complete")
                            break
                        time.sleep(0.8)

                    # --- SUCCESS DISPLAY ---
                    st.write("")
                    col_a, col_b = st.columns(2)
                    
                    # Tone coloring
                    indicator = "●"
                    color = "#48bb78" if data['sentiment'] == "POSITIVE" else "#f56565"
                    
                    col_a.metric("Tone Assessment", data['sentiment'])
                    col_b.metric("Accuracy Confidence", f"{data['confidence']*100:.1f}%")

                    st.markdown("##### Narrative Insight")
                    st.markdown(f"> {data['text_snippet']}...")
                
                except Exception as e:
                    st.error("Connection failed. Ensure the processing engine is active.")
        else:
            st.warning("A valid source link is required.")

with tab_history:
    try:
        history_response = requests.get(f"{API_URL}/history")
        if history_response.status_code == 200:
            raw_history = history_response.json()
            
            if raw_history:
                # Convert to DataFrame for professional table view
                df = pd.DataFrame(raw_history)
                
                # Cleanup: Format the Unix timestamp and hide internal IDs
                df['Time'] = pd.to_datetime(df['timestamp'], unit='s').dt.strftime('%Y-%m-%d %H:%M')
                df = df[['Time', 'sentiment', 'url']] # Reorder columns
                df.columns = ['Processed At', 'Sentiment', 'Source URL'] # Rename for user
                
                # Display Summary Chart
                st.write("##### Volume Trends")
                sentiment_counts = df['Sentiment'].value_counts()
                st.bar_chart(sentiment_counts, color="#2d3748", height=200)

                # Display Modern Table
                st.write("##### Detailed Audit Logs")
                st.dataframe(df, hide_index=True, use_container_width=True)
            else:
                st.info("No records found in the audit trail.")
    except:
        st.error("Audit module unavailable.")

# --- FOOTER ---
st.divider()
st.caption("This project focuses on distributed system rather than the AI functionality")