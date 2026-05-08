
import streamlit as st
import pandas as pd
import plotly.express as px
from openai import OpenAI
from PyPDF2 import PdfReader
import os

# =========================
# PAGE CONFIG
# =========================

st.set_page_config(
    page_title="AI Analytics Dashboard",
    layout="wide"
)

st.title("📊 AI Analytics Dashboard")

# =========================
# OPENAI
# =========================

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

# =========================
# FILE PARSER
# =========================

def parse_uploaded_file(file):
    if file.name.endswith(".csv"):
        return pd.read_csv(file)

    elif file.name.endswith(".xlsx"):
        return pd.read_excel(file)

    elif file.name.endswith(".pdf"):
        reader = PdfReader(file)

        text = ""

        for page in reader.pages:
            extracted = page.extract_text()

            if extracted:
                text += extracted

        return pd.DataFrame({
            "PDF_Content": [text]
        })

    return None

# =========================
# ANALYTICS
# =========================

def analyze_dataframe(df):
    return {
        "rows": len(df),
        "columns": len(df.columns),
        "missing_values": int(df.isnull().sum().sum()),
        "summary": df.describe(include="all").to_dict()
    }

# =========================
# AI INSIGHTS
# =========================

def generate_ai_insight(data):
    try:
        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are a senior business intelligence analyst."
                },
                {
                    "role": "user",
                    "content": f"""
                    Analyze this dataset summary:

                    {data}

                    Generate:
                    - Key trends
                    - Business risks
                    - Recommendations
                    - Performance insights
                    """
                }
            ]
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"AI Error: {e}"

# =========================
# SOCIAL POSTS
# =========================

def generate_social_posts(insights):
    try:
        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert social media strategist."
                },
                {
                    "role": "user",
                    "content": f"""
                    Create:
                    - LinkedIn post
                    - Twitter/X post
                    - Instagram caption

                    Based on:

                    {insights}
                    """
                }
            ]
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"Social Generator Error: {e}"

# =========================
# FILE UPLOAD
# =========================

uploaded_files = st.file_uploader(
    "Upload CSV, XLSX or PDF Files",
    type=["csv", "xlsx", "pdf"],
    accept_multiple_files=True
)

# =========================
# MAIN APP
# =========================

if uploaded_files:

    for file in uploaded_files:

        st.divider()

        st.header(f"📁 {file.name}")

        df = parse_uploaded_file(file)

        if df is not None:

            st.subheader("📄 Data Preview")

            st.dataframe(df.head())

            analysis = analyze_dataframe(df)

            st.subheader("📊 KPI Metrics")

            col1, col2, col3 = st.columns(3)

            col1.metric("Rows", analysis["rows"])
            col2.metric("Columns", analysis["columns"])
            col3.metric("Missing Values", analysis["missing_values"])

            numeric_cols = df.select_dtypes(include=["number"]).columns

            if len(numeric_cols) > 0:

                st.subheader("📈 Trend Analysis")

                chart = px.line(
                    df,
                    y=numeric_cols[0],
                    title=f"{numeric_cols[0]} Trend"
                )

                st.plotly_chart(
                    chart,
                    use_container_width=True
                )

                st.subheader("📉 Distribution")

                hist = px.histogram(
                    df,
                    x=numeric_cols[0]
                )

                st.plotly_chart(
                    hist,
                    use_container_width=True
                )

            st.subheader("🤖 AI Insights")

            with st.spinner("Generating AI insights..."):
                insights = generate_ai_insight(analysis)

            st.write(insights)

            st.subheader("📱 Social Media Content")

            with st.spinner("Generating social posts..."):
                posts = generate_social_posts(insights)

            st.code(posts)

else:
    st.info("Upload files to begin analysis.")
