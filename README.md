# 🌾 Project Samarth — Agriculture × Climate Q&A

**Project Samarth** is an intelligent, data-driven chatbot that answers natural-language questions about Indian **agriculture and climate data**.  
It combines **rainfall data (IMD 1901–2015)** and **crop production data (MoA 2009–2015)** to enable interactive, explainable analysis — all through a **Streamlit-powered interface**.

---

## 🚀 Overview

This project was built as part of the **Bharat Digital Fellowship Challenge** to demonstrate how public datasets can be made accessible and insightful through conversational AI.

Users can ask questions like:
- “Compare rainfall of Kerala and Tamil Nadu in 2008 and show top 3 crops.”
- “Which state had more total crop production in 2014 — Tamil Nadu or Gujarat?”
- “Analyze rainfall vs crop output correlation for Maharashtra (2010–2015).”
- “Which were the top 3 crops in Kerala in 2010?”

The system dynamically interprets the question, queries an optimized SQLite database, and generates formatted, data-backed responses with traceable sources.

---

## 🧠 Features

✅ **Conversational NLU-style interface** – understands natural questions  
✅ **Integrated data sources** – rainfall and crop production across Indian states  
✅ **Correlation tool** – calculates Pearson *r* for rainfall vs. crop yield trends  
✅ **Interactive Streamlit UI** – modern dark theme, gradient UI, tool traceability  
✅ **Offline operation** – uses preprocessed CSV data for reliability  
✅ **Citation-aware** – each response includes dataset title and source  

---

## 🗂️ Data Sources

| Dataset | Description | Years | Source |
|----------|--------------|-------|--------|
| **IMD Area-Weighted Annual Rainfall** | State-wise rainfall data (mm) | 1901–2015 | [data.gov.in - IMD](https://data.gov.in/) |
| **State/UT-wise Production of Principal Crops** | Crop-wise production in metric tonnes | 2009–2015 | [data.gov.in - MoA](https://data.gov.in/) |

---

## 🧩 Tech Stack

- **Frontend:** Streamlit  
- **Backend:** Python 3, SQLite  
- **Data Processing:** Pandas, NumPy  
- **Statistical Analysis:** SciPy (Pearson correlation)  
- **LLM Integration:** Groq API (Llama-3.1-8B-Instant)  
- **Deployment:** Streamlit Cloud  

---

## 🛠️ Local Setup

Clone and run locally:

```bash
git clone https://github.com/madhan-mohan14/Project-Samarth.git
cd Project-Samarth
pip install -r requirements.txt
streamlit run app.py
