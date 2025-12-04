**Strategic Content Intelligence Dashboard**

An interactive Streamlit dashboard that analyzes global streaming data to reveal insights on content trends, genres, creators, and strategic opportunities.


**Workflow Overview**

1. Data Preparation:

Run DA_Team_10.ipynb to clean and preprocess the raw dataset.

Export the processed file as data_file.csv.

2. Dashboard Execution:

Launch dashboard.py, which uses data_file.csv to power a multi-module dashboard:

a. Executive Overview (KPI tiles)

b. Content Explorer

c. Trend & Geographic Insights

d. Genre Intelligence

e. Creator Network

f. Strategic Recommendations


**Quick Setup**
1. Clone Repository
git clone https://github.com/yourusername/DA_Team_10.git
cd DA_Team_10

2. Install Dependencies
pip install -r requirements.txt


3. Add Dataset

Ensure data_file.csv (exported from DA_Team_10.ipynb) is placed in the same directory as dashboard.py.

4. Run App
streamlit run dashboard.py


**Folder Structure**
DA_Team_10/
│
├── DA_Team_10.ipynb       # Notebook for data cleaning & export
├── data_file.csv           # Cleaned dataset
├── dashboard.py            # Streamlit dashboard
├── requirements.txt        # Dependencies
└── README.md               # Documentation

**Notes**
1. All KPIs and charts update dynamically from the dataset.
2. Works with Python ≥ 3.8.
3. Ideal for data analysis, storytelling, and strategic insight generation.