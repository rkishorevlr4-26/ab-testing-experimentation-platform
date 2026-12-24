# 🧪 End-to-End A/B Testing & Experimentation Platform

🚀 **Live App:** [Launch Streamlit Dashboard](https://ab-testing-experimentation-platform-jkawkdoxmtpxrb3zb2a7wv.streamlit.app)

## 📌 Business Problem
Product teams often ship UI changes based on raw conversion percentages, risking revenue loss from random noise or flawed experiment setups. This platform automates the end-to-end statistical validation workflow—auditing raw traffic logs, verifying randomization integrity, and outputting a clear **Ship / Don't Ship** business decision.

## ⚙️ Key Features
* **Automated Data Quality Audit:** Detects and removes mismatched traffic exposures (e.g., `control` users shown `new_page`) and deduplicates repeat `user_id` entries before analysis.
* **Sample Ratio Mismatch (SRM) Check:** Runs a Chi-Square Goodness-of-Fit test ($\alpha = 0.01$) to confirm the 50/50 traffic split is unbiased.
* **Statistical Hypothesis Testing:** Executes a Two-Proportion Z-Test with adjustable significance levels ($\alpha$) and computes 95% Confidence Intervals.
* **Interactive Decision Engine:** Visualizes conversion rates with error bars in Plotly and outputs an automated **Ship / Don't Ship / Experiment Invalid** recommendation.

## 📊 Validation Results (`ab_data.csv`)
| Metric | Result |
| :--- | :--- |
| **Raw Records Audited** | 294,480 |
| **Mismatched Exposures Removed** | 3,893 |
| **SRM Check (Chi-Square)** | **PASS** ($p = 0.9453$) |
| **Control Conversion Rate** | 12.04% (145,274 users) |
| **Treatment Conversion Rate** | 11.88% (-1.31% relative lift) |
| **Two-Proportion Z-Test** | $p = 0.1897$ ($\alpha = 0.05$) |
| **Final Business Decision** | **DO NOT SHIP** (No statistically significant difference) |

## 🛠️ Tech Stack
* **Language:** Python 3
* **Statistics & Data:** Pandas, NumPy, SciPy, Statsmodels
* **Visualization & Deployment:** Plotly, Streamlit Community Cloud

## ▶️ Run Locally
```bash
git clone [https://github.com/YOUR_USERNAME/ab-testing-experimentation-platform.git](https://github.com/YOUR_USERNAME/ab-testing-experimentation-platform.git)
cd ab-testing-experimentation-platform
pip install -r requirements.txt
streamlit run app.py
