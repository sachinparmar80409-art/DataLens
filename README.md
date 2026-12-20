# 📊 DataLens — Smart Data Analysis & Visualization Platform

\<p align="center">
&#x20; \<strong>Turn Raw Data Into Meaningful Insights.\</strong>
&#x20; \<br/>
&#x20; Explore datasets, discover patterns, analyze statistics, and visualize what matters — all in one place.
\</p>

\<p align="center">   \<a href="[https://datalens-e6dkn4trgkwvuby8zrgb4e.streamlit.app/](https://datalens-e6dkn4trgkwvuby8zrgb4e.streamlit.app/)">     \<img src="[https://img.shields.io/badge/🚀\_Live_Demo-Visit_DataLens-00C7B7?style=for-the-badge](https://img.shields.io/badge/🚀_Live_Demo-Visit_DataLens-00C7B7?style=for-the-badge)" />   \</a>   \<a href="[https://github.com/sachinparmar80409-art/DataLens](https://github.com/sachinparmar80409-art/DataLens)">     \<img src="[https://img.shields.io/badge/GitHub-Repository-181717?style=for-the-badge&logo=github](https://img.shields.io/badge/GitHub-Repository-181717?style=for-the-badge\&logo=github)" />   \</a> \</p>

\<p align="center">   \<img src="[https://img.shields.io/badge/Python-3.x-3776AB?style=flat&logo=python&logoColor=white](https://img.shields.io/badge/Python-3.x-3776AB?style=flat\&logo=python\&logoColor=white)" />   \<img src="[https://img.shields.io/badge/Streamlit-Framework-FF4B4B?style=flat&logo=streamlit&logoColor=white](https://img.shields.io/badge/Streamlit-Framework-FF4B4B?style=flat\&logo=streamlit\&logoColor=white)" />   \<img src="[https://img.shields.io/badge/Pandas-Data_Analysis-150458?style=flat&logo=pandas](https://img.shields.io/badge/Pandas-Data_Analysis-150458?style=flat\&logo=pandas)" />   \<img src="[https://img.shields.io/badge/NumPy-Computing-013243?style=flat&logo=numpy](https://img.shields.io/badge/NumPy-Computing-013243?style=flat\&logo=numpy)" />   \<img src="[https://img.shields.io/badge/Matplotlib-Visualization-11557C?style=flat](https://img.shields.io/badge/Matplotlib-Visualization-11557C?style=flat)" />   \<img src="[https://img.shields.io/badge/Version-2.1.0-blue?style=flat](https://img.shields.io/badge/Version-2.1.0-blue?style=flat)" />   \<img src="[https://img.shields.io/badge/Deployment-Streamlit_Cloud-success?style=flat](https://img.shields.io/badge/Deployment-Streamlit_Cloud-success?style=flat)" /> \</p>

---

## 📌 Overview

**DataLens** is an interactive data analysis and visualization platform built with Python and Streamlit.

It transforms structured datasets into understandable summaries, statistical insights, and meaningful visualizations through an intuitive interface.

Instead of manually exploring large tables and writing repetitive analysis code, users can upload their datasets and explore their data through a centralized analytical workspace.

From dataset profiling and automated observations to interactive filtering and statistical visualization, DataLens brings essential data exploration capabilities together in one application.

> **Explore Your Data. Discover Insights. Visualize What Matters.**

## ✨ Key Features

### 1. 📂 Dataset Upload & Validation

- Upload CSV and Excel (`.xlsx`) datasets.
- Automatic dataset loading and validation.
- Detect missing values and duplicate rows.
- Identify duplicate column names.
- Supports a clean-data workflow.

### 2. 📊 Dataset Overview

- Total rows, columns, and cells.
- Numerical and categorical column counts.
- Dataset memory usage.
- File metadata and information.
- Data quality metrics.
- Statistical summary of numerical columns.
- Original dataset preview.

### 3. 💡 Automated Insights

- Automatically generated dataset observations.
- Numerical range and average analysis.
- Identification of high-variance columns.
- Most frequent categorical values.
- Numerical correlation analysis.
- Strongest numerical relationships.

### 4. 🔎 Interactive Data Explorer

- Search across all columns or selected columns.
- Categorical filtering.
- Numerical range filtering.
- Date-range filtering.
- View matching records dynamically.
- Explore filtered data without modifying the original dataset.

### 5. 📋 Column Profile

- Individual column analysis.
- Data type identification.
- Unique value counts.
- Missing value information.
- Minimum and maximum values.
- Mean, median, and standard deviation.
- Frequency distribution for categorical columns.
- Sample unique values.

### 6. 📈 Visualization Studio

Create visual representations of your data using different chart types:

| Visualization       | Purpose                                           |
| ------------------- | ------------------------------------------------- |
| Histogram           | Understand numerical distributions                |
| Box Plot            | Explore data spread and potential outliers        |
| Bar Chart           | Compare categorical frequencies                   |
| Scatter Plot        | Examine relationships between numerical variables |
| Line Chart          | Observe numerical patterns                        |
| Correlation Heatmap | Visualize numerical correlations                  |

- Interactive chart selection.
- Customizable visualization settings.
- High-resolution PNG chart downloads.

### 7. ⬇️ Export Workspace

- Dedicated export section.
- Export matching records from the data exploration workflow.

---

## ⚙️ Application Workflow

DataLens follows a structured data analysis pipeline:

```mermaid
flowchart TD
    A[Upload CSV / Excel Dataset] --> B[Read Dataset]
    B --> C[Validate Dataset]
    C --> D{Dataset Valid?}
    D -->|No| E[Display Validation Issues]
    D -->|Yes| F[Dataset Overview]
    F --> G[Automated Insights]
    F --> H[Interactive Data Explorer]
    F --> I[Column Profiling]
    F --> J[Visualization Studio]
    H --> K[Export Workspace]
    J --> L[Download Charts as PNG]
```

## 🛠️ Technology Stack

| Technology                | Role                                  |
| ------------------------- | ------------------------------------- |
| Python                    | Core programming language             |
| Streamlit                 | Interactive web application framework |
| Pandas                    | Data manipulation and analysis        |
| NumPy                     | Numerical computing                   |
| Matplotlib                | Data visualization                    |
| OpenPyXL                  | Excel file support                    |
| Git & GitHub              | Version control and project hosting   |
| Streamlit Community Cloud | Application deployment                |

## 📁 Project Structure

```text
DataLens/
│
├── app.py              # Main application and analysis logic
├── requirements.txt    # Project dependencies
├── .gitignore          # Files excluded from version control
└── README.md           # Project documentation
```

## 🚀 Getting Started

Follow these steps to run DataLens locally.

### 1. Clone the Repository

```bash
git clone https://github.com/sachinparmar80409-art/DataLens.git
```

### 2. Navigate to the Project Directory

```bash
cd DataLens
```

### 3. Create a Virtual Environment (Recommended)

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Run the Application

```bash
streamlit run app.py
```

The application will open in your default browser.

---

## 📋 Dataset Requirements

Current DataLens version supports:

- CSV (`.csv`)
- Excel (`.xlsx`)

**Current validation requirements:**

- Dataset must not be empty.
- Missing values are flagged.
- Duplicate rows are flagged.
- Duplicate column names are flagged.

Datasets containing these validation issues are not accepted in the current release. DataLens currently focuses on exploring clean datasets rather than automatically cleaning them.

## 🌐 Live Application

Try DataLens directly in your browser:

[**Launch DataLens — Live Demo**](https://datalens-e6dkn4trgkwvuby8zrgb4e.streamlit.app/)

No local installation is required to explore the deployed application.

## 🔮 Future Improvements

Potential enhancements for future releases:

- Automated data cleaning and preprocessing.
- Advanced exploratory data analysis (EDA).
- Additional statistical analysis.
- More interactive visualization options.
- Customizable analytical reports.
- Machine learning-based predictive analysis.
- Improved dataset export capabilities.

## 🎯 Learning Objectives

Building DataLens provided practical experience with:

- Python application development.
- Data manipulation using Pandas and NumPy.
- Exploratory Data Analysis (EDA).
- Statistical analysis and interpretation.
- Data visualization principles.
- Interactive application development using Streamlit.
- Handling CSV and Excel datasets.
- Git, GitHub, and cloud deployment.

## 👨‍💻 Author

**Sachin Parmar**

B.Tech — Artificial Intelligence & Machine Learning

- GitHub: [@sachinparmar80409-art](https://github.com/sachinparmar80409-art)
- Project: [DataLens Repository](https://github.com/sachinparmar80409-art/DataLens)
- Live Demo: [DataLens Application](https://datalens-e6dkn4trgkwvuby8zrgb4e.streamlit.app/)

---

\<p align="center">   \<strong>Turning Data Into Clarity. 📊\</strong>   \<br/>   Built with Python, curiosity, and a passion for data.   \<br/>\<br/>   ⭐ If you find DataLens interesting, consider starring the repository! \</p>
