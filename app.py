import io
import hashlib
import textwrap
from datetime import datetime

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st


# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="DataLens | Smart Data Analysis · v2.1.0",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# 2. CUSTOM STYLING
# =========================================================

st.markdown(
    """
    <style>
    /* Page spacing */
    .block-container {
        max-width: 1450px;
        padding-top: 1.7rem;
        padding-bottom: 3rem;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        border-right: 1px solid rgba(128, 128, 128, 0.18);
    }

    .brand-title {
        font-size: 1.8rem;
        font-weight: 850;
        letter-spacing: -1px;
        line-height: 1.2;
        margin-bottom: 0.15rem;
    }

    .brand-subtitle {
        color: var(--text-color);
        opacity: 0.65;
        font-size: 0.82rem;
        margin-bottom: 1rem;
    }

    .sidebar-credit {
        font-size: 0.82rem;
        line-height: 1.8;
        opacity: 0.78;
    }

    /* Hero */
    .hero {
        padding: 1.35rem 1.5rem;
        border: 1px solid rgba(128, 128, 128, 0.2);
        border-radius: 18px;
        background:
            linear-gradient(
                115deg,
                rgba(59, 130, 246, 0.13),
                rgba(14, 165, 233, 0.045)
            );
        margin-bottom: 1.2rem;
    }

    .hero h1 {
        font-size: clamp(1.8rem, 3vw, 2.55rem);
        font-weight: 850;
        letter-spacing: -1.2px;
        margin: 0 0 0.35rem 0;
        line-height: 1.15;
    }

    .hero p {
        margin: 0;
        opacity: 0.72;
        font-size: 0.98rem;
    }

    /* Section headers */
    h2, h3 {
        letter-spacing: -0.45px;
    }

    /* Metric cards */
    div[data-testid="stMetric"] {
        padding: 1rem 1.05rem;
        border: 1px solid rgba(128, 128, 128, 0.18);
        border-radius: 14px;
        background: rgba(128, 128, 128, 0.045);
    }

    div[data-testid="stMetricLabel"] {
        font-weight: 600;
    }

    /* Tabs */
    div[data-testid="stTabs"] button {
        font-weight: 650;
        padding-top: 0.65rem;
        padding-bottom: 0.65rem;
    }

    /* Inputs and buttons */
    div[data-testid="stFileUploader"] {
        border-radius: 14px;
    }

    .stButton button,
    .stDownloadButton button {
        border-radius: 10px;
        font-weight: 650;
        min-height: 2.6rem;
    }

    /* Small helper text */
    .muted-note {
        opacity: 0.68;
        font-size: 0.86rem;
    }

    /* Premium v2.1.0 polish */
    :root { --datalens-accent: #3B82F6; }
    .hero {
        position: relative;
        overflow: hidden;
        background: linear-gradient(115deg, rgba(59,130,246,.17), rgba(14,165,233,.06));
        box-shadow: 0 10px 30px rgba(15, 23, 42, .045);
    }
    .hero:after {
        content: "";
        position: absolute;
        width: 190px; height: 190px;
        right: -65px; top: -95px;
        border-radius: 50%;
        background: rgba(59,130,246,.10);
        pointer-events: none;
    }
    div[data-testid="stTabs"] [data-baseweb="tab-list"] { gap: .35rem; }
    div[data-testid="stTabs"] button[aria-selected="true"] {
        border-bottom-color: var(--datalens-accent);
    }
    div[data-testid="stDataFrame"] { border: 1px solid rgba(128,128,128,.16); border-radius: 12px; }
    .stButton button:hover, .stDownloadButton button:hover { border-color: var(--datalens-accent); }
    div[data-testid="stAlert"] { border-radius: 12px; }

    /* Reduce overly large vertical gaps */
    div[data-testid="stVerticalBlock"] > div:has(> .element-container) {
        gap: 0.35rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# 3. MATPLOTLIB DEFAULTS
# =========================================================

plt.rcParams.update(
    {
        "axes.titleweight": "bold",
        "axes.titlesize": 13,
        "axes.labelsize": 10,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "figure.titlesize": 14,
        "axes.spines.top": False,
        "axes.spines.right": False,
    }
)


# =========================================================
# 4. HELPER FUNCTIONS
# =========================================================

def read_dataset(file):
    """Read CSV or Excel files with a small CSV encoding fallback."""
    file_name = file.name.lower()

    if file_name.endswith(".csv"):
        try:
            file.seek(0)
            return pd.read_csv(file)
        except UnicodeDecodeError:
            file.seek(0)
            return pd.read_csv(file, encoding="latin-1")

    file.seek(0)
    return pd.read_excel(file)


def validate_dataset(dataframe):
    """Return a list of validation problems for the V1 clean-data scope."""
    issues = []

    if dataframe.empty:
        issues.append("The dataset is empty.")
        return issues

    if len(dataframe.columns) == 0:
        issues.append("The dataset does not contain any columns.")

    missing_count = int(dataframe.isna().sum().sum())
    duplicate_count = int(dataframe.duplicated().sum())
    duplicate_columns = dataframe.columns[
        dataframe.columns.duplicated()
    ].tolist()

    if missing_count:
        issues.append(f"{missing_count:,} missing values found.")

    if duplicate_count:
        issues.append(f"{duplicate_count:,} duplicate rows found.")

    if duplicate_columns:
        issues.append(
            "Duplicate column names found: "
            + ", ".join(map(str, duplicate_columns))
        )

    return issues


def make_column_information(dataframe):
    """Build a readable summary of every column."""
    rows = []

    for column in dataframe.columns:
        series = dataframe[column]

        if pd.api.types.is_numeric_dtype(series):
            category = "Numerical"
        elif pd.api.types.is_datetime64_any_dtype(series):
            category = "Date / Time"
        else:
            category = "Categorical"

        rows.append(
            {
                "Column": str(column),
                "Data Type": str(series.dtype),
                "Category": category,
                "Unique Values": int(series.nunique()),
            }
        )

    return pd.DataFrame(rows)


def get_filtered_data(dataframe):
    """Apply Explorer search, categorical, numeric and date filters."""
    result = dataframe.copy()

    search_text = st.session_state.get("search_text", "").strip()
    search_column = st.session_state.get("search_column")

    if search_text:
        if search_column == "All columns":
            matches = pd.Series(False, index=result.index)
            for column in result.columns:
                matches |= result[column].astype(str).str.contains(
                    search_text, case=False, na=False, regex=False
                )
            result = result[matches]
        elif search_column in result.columns:
            result = result[
                result[search_column].astype(str).str.contains(
                    search_text, case=False, na=False, regex=False
                )
            ]

    selected_category = st.session_state.get("category_filter", "None")
    selected_values = st.session_state.get("category_values", [])

    if (
        selected_category in result.columns
        and selected_category != "None"
        and selected_values
    ):
        result = result[result[selected_category].isin(selected_values)]

    selected_numeric = st.session_state.get("numeric_filter", "None")

    if selected_numeric in result.columns and selected_numeric != "None":
        minimum = float(dataframe[selected_numeric].min())
        maximum = float(dataframe[selected_numeric].max())
        selected_range = st.session_state.get(
            "numeric_range",
            (minimum, maximum),
        )

        if minimum < maximum:
            result = result[
                result[selected_numeric].between(
                    selected_range[0],
                    selected_range[1],
                )
            ]

    selected_date = st.session_state.get("date_filter", "None")
    selected_dates = st.session_state.get("date_range")
    if selected_date in result.columns and selected_dates:
        date_values = pd.to_datetime(result[selected_date], errors="coerce")
        start_date, end_date = selected_dates
        result = result[date_values.dt.date.between(start_date, end_date)]

    return result


def style_axes(ax):
    """Keep chart gridlines subtle and behind the data."""
    ax.set_axisbelow(True)
    ax.grid(axis="y", alpha=0.2, linestyle="--")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


_chart_download_counter = 0


def show_chart(fig, chart_name="datalens_chart"):
    """Display a chart and provide a high-resolution PNG download."""
    global _chart_download_counter
    _chart_download_counter += 1
    fig.tight_layout(pad=1.5)
    st.pyplot(fig, use_container_width=True)
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", dpi=220, bbox_inches="tight", facecolor="white")
    buffer.seek(0)
    safe_name = "".join(ch.lower() if ch.isalnum() else "_" for ch in str(chart_name)).strip("_")
    st.download_button(
        "⬇️ Download chart as PNG",
        data=buffer.getvalue(),
        file_name=f"datalens_{safe_name or 'chart'}.png",
        mime="image/png",
        key=f"chart_png_{_chart_download_counter}_{hashlib.md5(str(chart_name).encode()).hexdigest()[:7]}",
    )
    plt.close(fig)


# =========================================================
# 5. SIDEBAR
# =========================================================

with st.sidebar:
    st.markdown(
        '<div class="brand-title">📊 DataLens</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="brand-subtitle">Smart Data Analysis Platform</div>',
        unsafe_allow_html=True,
    )

    st.divider()

    st.markdown("#### Your workspace")
    st.caption(
        "Upload a clean dataset, explore records, understand columns "
        "and create only the charts you need."
    )

    st.divider()

    st.markdown("#### About")
    st.caption(
        "DataLens helps turn structured CSV and Excel data into "
        "clear summaries and useful visualizations."
    )

    st.divider()

    st.markdown(
        """
        <div class="sidebar-credit">
            <b>Created by</b><br>
            Sachin Parmar<br><br>
            <b>Version</b><br>
            2.1.0<br><br>
            Built with Python · Pandas · Streamlit
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# 6. MAIN HEADER
# =========================================================

st.markdown(
    """
    <div class="hero">
        <h1>Make your data easier to understand.</h1>
        <p>
            Upload a clean dataset, explore records, inspect columns
            and build meaningful visualizations — all in one workspace.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# 7. DATASET UPLOAD
# =========================================================

upload_col, help_col = st.columns([1.5, 1])

with upload_col:
    uploaded_file = st.file_uploader(
        "Upload your dataset",
        type=["csv", "xlsx"],
        help="Supported formats: CSV and Excel (.xlsx).",
    )

with help_col:
    st.markdown("#### Before you upload")
    st.markdown(
        """
        - Use a clean dataset.
        - Missing values are flagged during validation in this release.
        - Duplicate rows are flagged during validation in this release.
        """
    )

st.divider()


# =========================================================
# 8. EMPTY STATE
# =========================================================

if uploaded_file is None:
    st.subheader("Your analysis workspace is ready")

    st.caption(
        "Start by uploading a clean CSV or Excel file using the uploader above."
    )

    card1, card2, card3 = st.columns(3)

    with card1:
        st.markdown("### 📂 Upload")
        st.write("Bring your clean dataset into DataLens.")

    with card2:
        st.markdown("### 🔎 Explore")
        st.write("Search records and filter data without changing the original.")

    with card3:
        st.markdown("### 📈 Visualize")
        st.write("Choose a chart and inspect the patterns that matter.")

    st.info("No dataset uploaded yet. Your original file will remain unchanged.")


# =========================================================
# 9. LOAD AND VALIDATE
# =========================================================

else:
    try:
        df = read_dataset(uploaded_file)

        validation_issues = validate_dataset(df)

        if validation_issues:
            st.error(
                "This dataset does not meet the current DataLens clean-data "
                "clean-data requirements."
            )

            for issue in validation_issues:
                st.write(f"❌ {issue}")

            st.info(
                "Please upload a dataset with no missing values, "
                "no duplicate rows and unique column names."
            )

        else:
            st.success(f"Dataset loaded successfully · {uploaded_file.name}")

            numerical_columns = df.select_dtypes(
                include="number"
            ).columns.tolist()

            categorical_columns = df.select_dtypes(
                include=["object", "category", "bool", "string"]
            ).columns.tolist()

            datetime_columns = df.select_dtypes(
                include=["datetime"]
            ).columns.tolist()

            memory_size = df.memory_usage(deep=True).sum() / (1024 * 1024)
            file_size_kb = uploaded_file.size / 1024
            file_extension = uploaded_file.name.rsplit(".", 1)[-1].upper()
            detected_dates = [
                column for column in df.columns
                if pd.api.types.is_datetime64_any_dtype(df[column])
                or (df[column].dtype == "object" and pd.to_datetime(df[column], errors="coerce").notna().mean() >= 0.8)
            ]

            overview_tab, insights_tab, explorer_tab, profile_tab, visual_tab, export_tab = st.tabs(
                [
                    "📌 Overview",
                    "💡 Insights",
                    "🔎 Explorer",
                    "📋 Column Profile",
                    "📊 Visualizations",
                    "⬇️ Export",
                ]
            )

            # =================================================
            # TAB 1: OVERVIEW
            # =================================================

            with overview_tab:
                st.subheader("Dataset Overview")
                st.caption(
                    "A quick snapshot of the structure and quality of your data."
                )

                st.markdown("#### Dataset metadata")
                meta1, meta2, meta3, meta4 = st.columns(4)
                meta1.metric("File name", uploaded_file.name)
                meta2.metric("File format", file_extension)
                meta3.metric("File size", f"{file_size_kb:,.1f} KB")
                meta4.metric("Loaded at", datetime.now().strftime("%d %b %Y · %H:%M"))
                st.caption("Metadata describes the uploaded file and the dataset currently loaded in this session.")

                metric1, metric2, metric3 = st.columns(3)
                metric1.metric("Total Rows", f"{df.shape[0]:,}")
                metric2.metric("Total Columns", f"{df.shape[1]:,}")
                metric3.metric("Total Cells", f"{df.size:,}")

                metric4, metric5, metric6 = st.columns(3)
                metric4.metric("Numerical Columns", len(numerical_columns))
                metric5.metric("Categorical Columns", len(categorical_columns))
                metric6.metric("Memory Usage", f"{memory_size:.2f} MB")

                st.divider()

                st.subheader("Data Quality")
                quality1, quality2, quality3 = st.columns(3)
                quality1.metric("Missing Values", int(df.isna().sum().sum()))
                quality2.metric("Duplicate Rows", int(df.duplicated().sum()))
                quality3.metric(
                    "Unique Rows",
                    int(df.drop_duplicates().shape[0]),
                )

                st.divider()

                st.subheader("Column Information")
                column_info = make_column_information(df)
                st.dataframe(
                    column_info,
                    use_container_width=True,
                    hide_index=True,
                )

                st.divider()

                st.subheader("Statistical Summary")
                if numerical_columns:
                    st.dataframe(
                        df[numerical_columns].describe().T,
                        use_container_width=True,
                    )
                else:
                    st.info("No numerical columns were found in this dataset.")

                with st.expander("Preview original dataset"):
                    st.dataframe(
                        df.head(100),
                        use_container_width=True,
                        hide_index=True,
                    )

            # =================================================
            # TAB 2: AUTOMATED INSIGHTS
            # =================================================

            with insights_tab:
                st.subheader("Dataset Insights")
                st.caption("A concise, automatically generated reading of your dataset. These are descriptive signals, not causal conclusions.")

                insight_a, insight_b, insight_c = st.columns(3)
                insight_a.metric("Largest category column", max(categorical_columns, key=lambda c: df[c].nunique()) if categorical_columns else "—")
                insight_b.metric("Highest-variance column", max(numerical_columns, key=lambda c: df[c].var()) if numerical_columns and len(df) > 1 else "—")
                insight_c.metric("Date-like columns", len(detected_dates))

                st.divider()
                st.markdown("#### Key observations")
                observations = []
                if numerical_columns:
                    for column in numerical_columns:
                        values = df[column].dropna()
                        if not values.empty:
                            observations.append((float(values.std()) if len(values) > 1 else 0, f"**{column}** ranges from {values.min():,.3g} to {values.max():,.3g}; average {values.mean():,.3g}."))
                    if observations:
                        for _, sentence in sorted(observations, reverse=True)[:5]:
                            st.markdown(f"- {sentence}")
                if categorical_columns:
                    for column in categorical_columns[:5]:
                        top = df[column].astype(str).value_counts()
                        if not top.empty:
                            share = top.iloc[0] / len(df) * 100
                            st.markdown(f"- **{column}** has {df[column].nunique():,} distinct values; **{top.index[0]}** is most frequent ({share:.1f}% of rows).")
                if not numerical_columns and not categorical_columns:
                    st.info("No numerical or categorical columns are available for automatic observations.")

                if numerical_columns:
                    st.divider()
                    st.markdown("#### Strongest numerical relationships")
                    if len(numerical_columns) >= 2:
                        corr = df[numerical_columns].corr().abs()
                        pairs = []
                        for i, first in enumerate(numerical_columns):
                            for second in numerical_columns[i + 1:]:
                                value = corr.loc[first, second]
                                if pd.notna(value):
                                    pairs.append((float(value), first, second, float(df[numerical_columns].corr().loc[first, second])))
                        if pairs:
                            for strength, first, second, signed in sorted(pairs, reverse=True)[:5]:
                                direction = "positive" if signed >= 0 else "negative"
                                st.write(f"• **{first}** and **{second}**: {direction} correlation of **{signed:.2f}** (absolute strength {strength:.2f}).")
                            st.caption("Correlation measures association only; it does not establish causation.")
                        else:
                            st.info("Not enough valid numerical values to calculate relationships.")
                    else:
                        st.info("Add at least two numerical columns to inspect relationships.")

                st.divider()
                st.markdown("#### Numerical summary")
                if numerical_columns:
                    st.dataframe(df[numerical_columns].describe().T, use_container_width=True)
                else:
                    st.info("No numerical columns were detected.")

            # =================================================
            # TAB 3: DATA EXPLORER
            # =================================================

            with explorer_tab:
                st.subheader("Explore your data")
                st.caption(
                    "Find specific records and narrow the dataset using "
                    "search and filters. This does not modify the original file."
                )

                st.markdown("#### 🔍 Search records")
                search_col, search_value_col = st.columns([1, 2])

                with search_col:
                    search_column = st.selectbox(
                        "Search within column",
                        ["All columns"] + df.columns.tolist(),
                        key="search_column",
                    )

                with search_value_col:
                    st.text_input(
                        "What are you looking for?",
                        placeholder="Type a name, category or value...",
                        key="search_text",
                    )

                st.markdown("#### ⚙️ Filters")

                filter_col1, filter_col2 = st.columns(2)

                with filter_col1:
                    filterable_categories = [
                        column
                        for column in categorical_columns
                        if df[column].nunique() <= 100
                    ]

                    if filterable_categories:
                        selected_category = st.selectbox(
                            "Categorical filter",
                            ["None"] + filterable_categories,
                            key="category_filter",
                            help="Choose a category column, then select one or more values.",
                        )

                        if selected_category != "None":
                            category_options = sorted(
                                df[selected_category].dropna().unique().tolist(),
                                key=str,
                            )

                            st.multiselect(
                                "Choose category values",
                                category_options,
                                key="category_values",
                            )
                    else:
                        st.caption("No suitable categorical columns for filtering.")

                with filter_col2:
                    if numerical_columns:
                        selected_numeric = st.selectbox(
                            "Numerical filter",
                            ["None"] + numerical_columns,
                            key="numeric_filter",
                            help="Choose a numerical column to filter by range.",
                        )

                        if selected_numeric != "None":
                            min_value = float(df[selected_numeric].min())
                            max_value = float(df[selected_numeric].max())

                            if min_value < max_value:
                                st.slider(
                                    "Select value range",
                                    min_value=min_value,
                                    max_value=max_value,
                                    value=(min_value, max_value),
                                    key="numeric_range",
                                )
                            else:
                                st.caption(
                                    "This column has only one distinct numerical value."
                                )
                    else:
                        st.caption("No numerical columns available for range filtering.")

                if detected_dates:
                    date_filter_column = st.selectbox(
                        "Date range filter", ["None"] + detected_dates, key="date_filter"
                    )
                    if date_filter_column != "None":
                        parsed_dates = pd.to_datetime(df[date_filter_column], errors="coerce").dropna()
                        if not parsed_dates.empty:
                            date_min, date_max = parsed_dates.min().date(), parsed_dates.max().date()
                            st.date_input(
                                "Choose date range", value=(date_min, date_max),
                                min_value=date_min, max_value=date_max, key="date_range"
                            )
                else:
                    st.caption("No date-like columns detected for date filtering.")

                filtered_df = get_filtered_data(df)

                st.divider()
                st.subheader("Matching records")

                result_metric1, result_metric2, result_metric3 = st.columns(3)
                result_metric1.metric("Matching Rows", f"{len(filtered_df):,}")
                result_metric2.metric("Total Rows", f"{len(df):,}")
                result_metric3.metric(
                    "Rows Hidden",
                    f"{len(df) - len(filtered_df):,}",
                )

                if filtered_df.empty:
                    st.warning(
                        "No records match the current search and filter selections. "
                        "Try changing or clearing your filters."
                    )
                else:
                    st.dataframe(
                        filtered_df.head(500),
                        use_container_width=True,
                        hide_index=True,
                    )

                    st.caption(
                        f"Showing {min(len(filtered_df), 500):,} of "
                        f"{len(filtered_df):,} matching rows. "
                        "Use the Export tab to download all matching rows."
                    )

            # =================================================
            # TAB 4: COLUMN PROFILE
            # =================================================

            with profile_tab:
                st.subheader("Column Profile")
                st.caption(
                    "Select a column to understand its type, values and statistics."
                )

                selected_column = st.selectbox(
                    "Choose a column",
                    df.columns.tolist(),
                    key="profile_column",
                )

                series = df[selected_column]

                profile_metric1, profile_metric2, profile_metric3 = st.columns(3)
                profile_metric1.metric("Data Type", str(series.dtype))
                profile_metric2.metric("Unique Values", f"{series.nunique():,}")
                profile_metric3.metric(
                    "Missing Values",
                    f"{series.isna().sum():,}",
                )

                st.divider()

                if pd.api.types.is_numeric_dtype(series):
                    st.markdown("#### Numerical statistics")

                    stats = pd.DataFrame(
                        {
                            "Metric": [
                                "Minimum",
                                "Maximum",
                                "Mean",
                                "Median",
                                "Standard Deviation",
                            ],
                            "Value": [
                                series.min(),
                                series.max(),
                                series.mean(),
                                series.median(),
                                series.std(),
                            ],
                        }
                    )

                    st.dataframe(
                        stats,
                        use_container_width=True,
                        hide_index=True,
                    )
                else:
                    st.markdown("#### Most frequent values")

                    frequency = (
                        series.value_counts()
                        .head(10)
                        .rename_axis("Value")
                        .reset_index(name="Frequency")
                    )

                    st.dataframe(
                        frequency,
                        use_container_width=True,
                        hide_index=True,
                    )

                st.divider()
                st.markdown("#### Sample unique values")

                unique_values = (
                    series.drop_duplicates()
                    .head(30)
                    .rename("Sample Value")
                    .reset_index(drop=True)
                    .to_frame()
                )

                st.dataframe(
                    unique_values,
                    use_container_width=True,
                    hide_index=True,
                )

            # =================================================
            # TAB 5: VISUALIZATION STUDIO
            # =================================================

            with visual_tab:
                st.subheader("Visualization Studio")
                st.caption(
                    "Choose one chart at a time. DataLens will not generate "
                    "unrequested charts automatically."
                )

                chart_options = []

                if numerical_columns:
                    chart_options.extend(["Histogram", "Box Plot"])

                if categorical_columns:
                    chart_options.append("Bar Chart")

                if len(numerical_columns) >= 2:
                    chart_options.extend(
                        [
                            "Scatter Plot",
                            "Line Chart",
                            "Correlation Heatmap",
                        ]
                    )

                if not chart_options:
                    st.info(
                        "This dataset does not contain suitable columns "
                        "for the available chart types."
                    )
                else:
                    selected_chart = st.selectbox(
                        "Choose a visualization",
                        ["Choose a chart..."] + chart_options,
                        key="chart_type",
                    )

                    st.divider()

                    # -----------------------------------------
                    # HISTOGRAM
                    # -----------------------------------------

                    if selected_chart == "Histogram":
                        chart_col, setting_col = st.columns([2, 1])

                        with chart_col:
                            column = st.selectbox(
                                "Numerical column",
                                numerical_columns,
                                key="hist_column",
                            )

                        with setting_col:
                            bins = st.slider(
                                "Number of bins",
                                min_value=5,
                                max_value=50,
                                value=20,
                                key="hist_bins",
                            )

                        fig, ax = plt.subplots(figsize=(9, 4.8))
                        ax.hist(
                            df[column],
                            bins=bins,
                            edgecolor="white",
                            linewidth=0.8,
                            alpha=0.88,
                        )
                        ax.set_title(f"Distribution of {column}", pad=14)
                        ax.set_xlabel(column)
                        ax.set_ylabel("Frequency")
                        style_axes(ax)
                        show_chart(fig, "histogram")

                    # -----------------------------------------
                    # BAR CHART - IMPROVED
                    # -----------------------------------------

                    elif selected_chart == "Bar Chart":
                        st.markdown("#### Category frequency")
                        st.caption(
                            "Long category names are displayed horizontally "
                            "so labels remain readable."
                        )

                        chart_col, setting_col = st.columns([2, 1])

                        with chart_col:
                            column = st.selectbox(
                                "Categorical column",
                                categorical_columns,
                                key="bar_column",
                            )

                        with setting_col:
                            top_n = st.slider(
                                "Maximum categories",
                                min_value=3,
                                max_value=30,
                                value=10,
                                key="bar_limit",
                            )

                        counts = (
                            df[column]
                            .astype(str)
                            .value_counts()
                            .head(top_n)
                            .sort_values(ascending=True)
                        )

                        if counts.empty:
                            st.info("There are no category values to display.")
                        else:
                            labels = [
                                textwrap.fill(str(label), width=32)
                                for label in counts.index
                            ]

                            chart_height = min(
                                12,
                                max(4.2, 0.48 * len(counts) + 1.5),
                            )

                            fig, ax = plt.subplots(
                                figsize=(10, chart_height)
                            )

                            bars = ax.barh(
                                labels,
                                counts.values,
                                height=0.68,
                                alpha=0.9,
                                edgecolor="white",
                                linewidth=0.7,
                            )

                            ax.set_title(
                                f"Top {len(counts)} categories in {column}",
                                loc="left",
                                pad=16,
                            )
                            ax.set_xlabel("Number of records")
                            ax.set_ylabel("")
                            ax.grid(axis="x", alpha=0.22, linestyle="--")
                            ax.grid(axis="y", visible=False)
                            ax.set_axisbelow(True)
                            ax.spines["top"].set_visible(False)
                            ax.spines["right"].set_visible(False)
                            ax.spines["left"].set_visible(False)
                            ax.tick_params(axis="y", length=0, pad=8)

                            max_count = int(counts.max())
                            ax.set_xlim(0, max_count * 1.18 if max_count else 1)

                            for bar, value in zip(bars, counts.values):
                                ax.text(
                                    bar.get_width() + max_count * 0.015,
                                    bar.get_y() + bar.get_height() / 2,
                                    f"{int(value):,}",
                                    va="center",
                                    ha="left",
                                    fontsize=9,
                                    fontweight="bold",
                                )

                            show_chart(fig, "bar_chart")

                            st.caption(
                                "Showing the most frequent categories. "
                                "Increase the category limit to see more."
                            )

                    # -----------------------------------------
                    # SCATTER PLOT
                    # -----------------------------------------

                    elif selected_chart == "Scatter Plot":
                        x_col, y_col = st.columns(2)

                        with x_col:
                            x = st.selectbox(
                                "X-axis",
                                numerical_columns,
                                key="scatter_x",
                            )

                        with y_col:
                            default_y_index = (
                                1 if len(numerical_columns) > 1 else 0
                            )
                            y = st.selectbox(
                                "Y-axis",
                                numerical_columns,
                                index=default_y_index,
                                key="scatter_y",
                            )

                        if x == y:
                            st.warning(
                                "Choose two different numerical columns "
                                "for a scatter plot."
                            )
                        else:
                            plot_df = df[[x, y]].dropna()

                            if len(plot_df) > 3000:
                                plot_df = plot_df.sample(
                                    3000,
                                    random_state=42,
                                )
                                st.caption(
                                    "A random sample of 3,000 rows is shown "
                                    "to keep the chart responsive."
                                )

                            fig, ax = plt.subplots(figsize=(9, 5))
                            ax.scatter(
                                plot_df[x],
                                plot_df[y],
                                alpha=0.58,
                                s=28,
                            )
                            ax.set_title(f"{y} vs {x}", loc="left", pad=14)
                            ax.set_xlabel(x)
                            ax.set_ylabel(y)
                            style_axes(ax)
                            show_chart(fig, "scatter_plot")

                    # -----------------------------------------
                    # BOX PLOT
                    # -----------------------------------------

                    elif selected_chart == "Box Plot":
                        column = st.selectbox(
                            "Numerical column",
                            numerical_columns,
                            key="box_column",
                        )

                        fig, ax = plt.subplots(figsize=(9, 3.8))
                        ax.boxplot(
                            df[column].dropna(),
                            vert=False,
                            patch_artist=True,
                            widths=0.45,
                        )
                        ax.set_title(
                            f"Spread and outliers in {column}",
                            loc="left",
                            pad=14,
                        )
                        ax.set_xlabel(column)
                        ax.set_yticks([])
                        ax.grid(axis="x", alpha=0.2, linestyle="--")
                        ax.spines["top"].set_visible(False)
                        ax.spines["right"].set_visible(False)
                        ax.spines["left"].set_visible(False)
                        show_chart(fig, "box_plot")

                    # -----------------------------------------
                    # LINE CHART
                    # -----------------------------------------

                    elif selected_chart == "Line Chart":
                        x_col, y_col = st.columns(2)

                        with x_col:
                            x = st.selectbox(
                                "X-axis",
                                numerical_columns,
                                key="line_x",
                            )

                        with y_col:
                            default_y_index = (
                                1 if len(numerical_columns) > 1 else 0
                            )
                            y = st.selectbox(
                                "Y-axis",
                                numerical_columns,
                                index=default_y_index,
                                key="line_y",
                            )

                        if x == y:
                            st.warning(
                                "Choose two different numerical columns "
                                "for a line chart."
                            )
                        else:
                            line_df = (
                                df[[x, y]]
                                .dropna()
                                .sort_values(x)
                            )

                            if len(line_df) > 5000:
                                line_df = line_df.iloc[
                                    np.linspace(
                                        0,
                                        len(line_df) - 1,
                                        5000,
                                        dtype=int,
                                    )
                                ]
                                st.caption(
                                    "A sample of up to 5,000 sorted rows "
                                    "is shown to keep the chart responsive."
                                )

                            fig, ax = plt.subplots(figsize=(9, 4.8))
                            ax.plot(
                                line_df[x],
                                line_df[y],
                                linewidth=1.8,
                                alpha=0.9,
                            )
                            ax.set_title(f"{y} by {x}", loc="left", pad=14)
                            ax.set_xlabel(x)
                            ax.set_ylabel(y)
                            style_axes(ax)
                            show_chart(fig, "line_chart")

                    # -----------------------------------------
                    # CORRELATION HEATMAP
                    # -----------------------------------------

                    elif selected_chart == "Correlation Heatmap":
                        default_columns = numerical_columns[
                            : min(10, len(numerical_columns))
                        ]

                        columns = st.multiselect(
                            "Choose numerical columns",
                            numerical_columns,
                            default=default_columns,
                            key="heatmap_columns",
                        )

                        if len(columns) < 2:
                            st.warning(
                                "Select at least two numerical columns "
                                "to create a correlation heatmap."
                            )
                        else:
                            correlation = df[columns].corr()

                            size = min(11, max(5.5, len(columns) * 0.85))
                            fig, ax = plt.subplots(figsize=(size, size * 0.78))

                            heatmap = ax.imshow(
                                correlation,
                                cmap="coolwarm",
                                vmin=-1,
                                vmax=1,
                                aspect="auto",
                            )

                            ax.set_xticks(range(len(columns)))
                            ax.set_yticks(range(len(columns)))
                            ax.set_xticklabels(
                                columns,
                                rotation=35,
                                ha="right",
                            )
                            ax.set_yticklabels(columns)

                            for row in range(len(columns)):
                                for col in range(len(columns)):
                                    value = correlation.iloc[row, col]
                                    if pd.notna(value):
                                        ax.text(
                                            col,
                                            row,
                                            f"{value:.2f}",
                                            ha="center",
                                            va="center",
                                            fontsize=8,
                                        )

                            ax.set_title(
                                "Correlation between numerical columns",
                                loc="left",
                                pad=14,
                            )

                            fig.colorbar(
                                heatmap,
                                ax=ax,
                                fraction=0.046,
                                pad=0.04,
                                label="Correlation",
                            )

                            show_chart(fig, "correlation_heatmap")
                            st.caption(
                                "Correlation describes how two numerical "
                                "columns move together; it does not prove causation."
                            )

                    else:
                        st.info(
                            "Select a chart type above. Your visualization "
                            "will appear here."
                        )

            # =================================================
            # TAB 6: EXPORT
            # =================================================

            with export_tab:
                st.subheader("Export your data")
                st.caption(
                    "Download the original dataset, the currently filtered "
                    "Explorer results, or a column profile."
                )

                export_col1, export_col2 = st.columns(2)

                with export_col1:
                    st.markdown("#### Original dataset")
                    st.write(
                        "Download the full dataset exactly as it was uploaded."
                    )

                    original_csv = df.to_csv(index=False).encode("utf-8")
                    st.download_button(
                        "⬇️ Download original CSV",
                        data=original_csv,
                        file_name="datalens_original.csv",
                        mime="text/csv",
                        use_container_width=True,
                    )

                with export_col2:
                    st.markdown("#### Filtered dataset")
                    export_df = get_filtered_data(df)

                    st.metric(
                        "Matching records",
                        f"{len(export_df):,}",
                    )

                    filtered_csv = export_df.to_csv(
                        index=False
                    ).encode("utf-8")

                    st.download_button(
                        "⬇️ Download filtered CSV",
                        data=filtered_csv,
                        file_name="datalens_filtered.csv",
                        mime="text/csv",
                        use_container_width=True,
                    )

                st.divider()

                st.markdown("#### Column profile")
                profile_df = pd.DataFrame(
                    {
                        "Column": df.columns,
                        "Data Type": df.dtypes.astype(str).values,
                        "Unique Values": [
                            df[column].nunique()
                            for column in df.columns
                        ],
                        "Missing Values": [
                            int(df[column].isna().sum())
                            for column in df.columns
                        ],
                    }
                )

                st.dataframe(
                    profile_df,
                    use_container_width=True,
                    hide_index=True,
                )

                profile_csv = profile_df.to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(
                    "⬇️ Download column profile",
                    data=profile_csv,
                    file_name="datalens_column_profile.csv",
                    mime="text/csv",
                )

    except Exception as error:
        st.error(
            "DataLens could not process this file. "
            "Please check that it is a valid CSV or Excel file."
        )
        with st.expander("Technical details"):
            st.exception(error)
