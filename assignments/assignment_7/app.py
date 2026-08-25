import os
from datetime import datetime

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from google import genai


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Life-OS | Wellbeing Dashboard",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>
        .main {
            background-color: #0e1117;
        }

        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
        }

        .dashboard-title {
            font-size: 42px;
            font-weight: 800;
            margin-bottom: 0;
        }

        .dashboard-subtitle {
            color: #9ca3af;
            font-size: 17px;
            margin-bottom: 30px;
        }

        .section-title {
            font-size: 24px;
            font-weight: 700;
            margin-top: 25px;
            margin-bottom: 15px;
        }

        .coach-box {
            padding: 20px;
            border-radius: 12px;
            border: 1px solid #30363d;
            background-color: #161b22;
        }

        .footer {
            text-align: center;
            color: #6b7280;
            margin-top: 50px;
            padding: 20px;
        }
    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# LOAD ENVIRONMENT VARIABLES
# ============================================================

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")


# ============================================================
# GEMINI CLIENT
# ============================================================

def get_gemini_client():
    if not GEMINI_API_KEY:
        return None

    return genai.Client(api_key=GEMINI_API_KEY)


# ============================================================
# LOAD DATA
# ============================================================

@st.cache_data
def load_data():
    df = pd.read_csv("screentime.csv")

    df["Date"] = pd.to_datetime(df["Date"])

    return df


try:
    df = load_data()
except FileNotFoundError:
    st.error(
        "screentime.csv was not found. "
        "Please make sure the CSV file is in the same folder as app.py."
    )
    st.stop()


# ============================================================
# DATA VALIDATION
# ============================================================

required_columns = [
    "Date",
    "App_Name",
    "Category",
    "Minutes_Used"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    st.error(
        f"Missing required columns: {', '.join(missing_columns)}"
    )
    st.stop()


df["Minutes_Used"] = pd.to_numeric(
    df["Minutes_Used"],
    errors="coerce"
)

df = df.dropna(subset=["Minutes_Used"])


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.title("⚙️ Life-OS Controls")

st.sidebar.markdown(
    "### Daily Controls"
)

available_dates = sorted(
    df["Date"].dt.date.unique(),
    reverse=True
)

selected_date = st.sidebar.selectbox(
    "📅 Select a day",
    available_dates
)

daily_goal = st.sidebar.slider(
    "🎯 Daily Screen-Time Goal",
    min_value=60,
    max_value=720,
    value=240,
    step=15,
    help="Maximum screen time you want to allow yourself per day."
)

st.sidebar.markdown("---")

st.sidebar.markdown(
    "### About Life-OS"
)

st.sidebar.info(
    "Life-OS transforms screen-time data into actionable "
    "lifestyle insights using Gemini."
)


# ============================================================
# FILTER SELECTED DAY
# ============================================================

selected_day_df = df[
    df["Date"].dt.date == selected_date
].copy()


# ============================================================
# DAILY STATISTICS
# ============================================================

today_total = int(
    selected_day_df["Minutes_Used"].sum()
)

today_hours = today_total / 60

app_usage = (
    selected_day_df
    .groupby("App_Name")["Minutes_Used"]
    .sum()
    .sort_values(ascending=False)
)

if not app_usage.empty:
    most_used_app = app_usage.index[0]
    most_used_app_minutes = int(app_usage.iloc[0])
else:
    most_used_app = "No data"
    most_used_app_minutes = 0


goal_difference = today_total - daily_goal


# ============================================================
# HEADER
# ============================================================

st.markdown(
    '<div class="dashboard-title">🧠 Life-OS</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="dashboard-subtitle">'
    "Your personal digital wellbeing command center"
    "</div>",
    unsafe_allow_html=True
)


# ============================================================
# SHAREABLE ACCOUNTABILITY LINK
# ============================================================

st.query_params["date"] = str(selected_date)
st.query_params["minutes"] = str(today_total)


share_url = (
    f"?date={selected_date}"
    f"&minutes={today_total}"
)

st.caption(
    f"🔗 Accountability URL parameters: `{share_url}`"
)


# ============================================================
# KPI ROW
# ============================================================

col1, col2, col3, col4 = st.columns(4)


with col1:
    st.metric(
        label="📱 Total Screen Time",
        value=f"{today_total} min",
        delta=f"{today_hours:.1f} hours"
    )


with col2:
    st.metric(
        label="🔥 Most Used App",
        value=most_used_app,
        delta=f"{most_used_app_minutes} min"
    )


with col3:
    st.metric(
        label="🎯 Daily Goal",
        value=f"{daily_goal} min",
        delta=f"{goal_difference:+d} min",
        delta_color="inverse"
    )


with col4:
    if goal_difference <= 0:
        status = "ON TRACK"
    elif goal_difference <= 60:
        status = "SLIGHTLY OVER"
    else:
        status = "OVER LIMIT"

    st.metric(
        label="🧠 Status",
        value=status
    )


# ============================================================
# SEVERITY MESSAGE
# ============================================================

st.markdown(
    '<div class="section-title">Daily Status</div>',
    unsafe_allow_html=True
)

if today_total <= daily_goal:
    st.success(
        "✅ You're within your daily screen-time goal. "
        "Keep protecting your attention."
    )

elif today_total <= daily_goal + 60:
    st.warning(
        "⚠️ You're slightly above your goal. "
        "This is recoverable — don't let one bad day become a habit."
    )

else:
    st.error(
        "🚨 You're significantly above your screen-time goal. "
        "Your attention is being consumed faster than you're protecting it."
    )


# ============================================================
# SCREEN-TIME TREND
# ============================================================

st.markdown(
    '<div class="section-title">📈 Screen-Time Trend</div>',
    unsafe_allow_html=True
)

daily_totals = (
    df.groupby("Date")["Minutes_Used"]
    .sum()
    .sort_index()
)

trend_df = pd.DataFrame({
    "Screen Time (minutes)": daily_totals
})

st.line_chart(
    trend_df,
    use_container_width=True
)


# ============================================================
# CATEGORY ANALYSIS
# ============================================================

st.markdown(
    '<div class="section-title">📊 Today's Usage Breakdown</div>',
    unsafe_allow_html=True
)

col_left, col_right = st.columns(2)


with col_left:

    category_usage = (
        selected_day_df
        .groupby("Category")["Minutes_Used"]
        .sum()
        .sort_values(ascending=False)
    )

    st.bar_chart(
        category_usage,
        use_container_width=True
    )


with col_right:

    st.markdown("### Category Summary")

    category_table = (
        category_usage
        .reset_index()
        .rename(
            columns={
                "Minutes_Used": "Minutes"
            }
        )
    )

    category_table["Hours"] = (
        category_table["Minutes"] / 60
    ).round(2)

    st.dataframe(
        category_table,
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# APP USAGE
# ============================================================

st.markdown(
    '<div class="section-title">📱 App Usage</div>',
    unsafe_allow_html=True
)

app_table = (
    selected_day_df
    .groupby(["App_Name", "Category"])["Minutes_Used"]
    .sum()
    .reset_index()
    .sort_values(
        "Minutes_Used",
        ascending=False
    )
)

app_table["Hours"] = (
    app_table["Minutes_Used"] / 60
).round(2)

st.dataframe(
    app_table,
    use_container_width=True,
    hide_index=True
)


# ============================================================
# DATA BRIDGE
# ============================================================

def create_data_bridge(day_data):
    """
    Convert the selected day's Pandas data
    into a clean text representation for Gemini.
    """

    category_summary = (
        day_data
        .groupby("Category")["Minutes_Used"]
        .sum()
        .sort_values(ascending=False)
    )

    app_summary = (
        day_data
        .groupby("App_Name")["Minutes_Used"]
        .sum()
        .sort_values(ascending=False)
    )

    category_string = category_summary.to_string()

    app_string = app_summary.to_string()

    total_minutes = int(
        day_data["Minutes_Used"].sum()
    )

    bridge = f"""
DATE:
{selected_date}

TOTAL SCREEN TIME:
{total_minutes} minutes
{total_minutes / 60:.2f} hours

DAILY GOAL:
{daily_goal} minutes

DIFFERENCE FROM GOAL:
{total_minutes - daily_goal} minutes

CATEGORY USAGE:
{category_string}

APP USAGE:
{app_string}
"""

    return bridge


# ============================================================
# GEMINI SYSTEM PROMPT
# ============================================================

def generate_coaching_prompt(data_summary):

    prompt = f"""
You are Life-OS, a brutally honest but fair personal
productivity and lifestyle coach.

Your job is NOT to shame the user.

Your job is to analyze their digital behavior and tell
them what their screen-time habits are costing them
in terms of attention, physical activity, learning,
sleep, relationships, and real-world experiences.

Here is the user's screen-time data:

---------------- DATA ----------------

{data_summary}

-------------- END DATA --------------

Analyze this data carefully.

Your response MUST:

1. Start with a short overall assessment.

2. Identify the biggest source of wasted or excessive
   screen time.

3. Compare actual usage with the user's daily goal.

4. Analyze the categories separately.

5. Identify whether the user's screen time appears
   productive, recreational, or potentially wasteful.

6. Do NOT simply say:
   "Use your phone less."

7. Provide concrete physical-world replacements.

For example:

If Social Media is excessive:
- walking
- gym
- meeting friends
- reading
- outdoor activities

If Entertainment is excessive:
- sports
- cooking
- meal preparation
- hobbies
- music practice

If Gaming is excessive:
- exercise
- social activities
- learning a skill
- outdoor activities

If Education or Coding is high:
- acknowledge that productive screen time
  may have legitimate value.

8. Give exactly 3 high-impact actions the user should
   take tomorrow.

9. Give one realistic rule for reducing digital
   distraction.

10. Be direct and specific.

11. Never insult the user.

12. Do not make medical diagnoses.

13. Keep the response practical rather than motivational
    fluff.

Use this structure:

## Verdict

## What Your Data Says

## Biggest Problem

## Real-World Replacements

## Tomorrow's 3 Actions

## One Rule

The tone should be:

Brutal but fair.
Direct but constructive.
Specific rather than generic.
"""

    return prompt


# ============================================================
# GEMINI API FUNCTION
# ============================================================

def get_ai_coaching(data_summary):

    client = get_gemini_client()

    if client is None:
        return (
            "⚠️ Gemini API key is not configured.\n\n"
            "Add your GEMINI_API_KEY to the `.env` file "
            "before running the application."
        )

    prompt = generate_coaching_prompt(
        data_summary
    )

    try:

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        return response.text

    except Exception as error:

        return (
            "❌ Gemini could not generate the coaching "
            "response.\n\n"
            f"Error: {error}"
        )


# ============================================================
# AI COACH SECTION
# ============================================================

st.markdown(
    '<div class="section-title">🤖 Your AI Life Coach</div>',
    unsafe_allow_html=True
)

st.write(
    "Gemini analyzes your actual screen-time behavior "
    "and turns it into practical lifestyle advice."
)


data_summary = create_data_bridge(
    selected_day_df
)


with st.expander("🔍 View AI Data Bridge"):
    st.code(
        data_summary,
        language="text"
    )


if st.button(
    "🧠 Analyze My Day",
    type="primary",
    use_container_width=True
):

    with st.spinner(
        "Life-OS is analyzing your digital habits..."
    ):

        coaching = get_ai_coaching(
            data_summary
        )

    if today_total > daily_goal + 120:

        st.warning(
            "🚨 High Screen-Time Day"
        )

    elif today_total > daily_goal:

        st.warning(
            "⚠️ Above Your Daily Goal"
        )

    else:

        st.info(
            "✅ You're Within Your Goal"
        )

    st.markdown(
        '<div class="coach-box">',
        unsafe_allow_html=True
    )

    st.markdown(coaching)

    st.markdown(
        "</div>",
        unsafe_allow_html=True
    )


# ============================================================
# RAW DATA
# ============================================================

with st.expander("📂 View Raw Screen-Time Data"):

    display_df = selected_day_df.copy()

    display_df["Date"] = (
        display_df["Date"]
        .dt.strftime("%Y-%m-%d")
    )

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    """
    <div class="footer">
        <p>🧠 Life-OS — Digital Wellbeing Command Center</p>
        <p>Built for MirAI School of Technology Virtual Summer Internship 2026</p>
    </div>
    """,
    unsafe_allow_html=True
)