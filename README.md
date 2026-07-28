# 🏷️ FMCG Trade Promotion Optimizer & Multi-Scenario Simulator

An interactive web application built with Python & Streamlit for Trade Marketing, Revenue Growth Management (RGM), and Key Account Managers (KAM) in FMCG companies.

## 🚀 Features
1. **Dataset Integration**: Upload historical sales data (CSV) and automatically calculate Price Elasticity of Demand (PED).
2. **Optimization Engine**: Leverage `scipy` to automatically find the optimal discount percentage to maximize Net Profit.
3. **Multi-Scenario Comparison**: Side-by-side A/B/C testing of promotional discounts, with clear visualizations of Volume, Revenue, and Profit.
4. **Interactive Dashboard & Export**: Fully interactive UI with Plotly charts and functionality to export simulation data to Excel.

## 🛠️ Setup Instructions

1. **Install Dependencies**
   Ensure you have Python 3.10+ installed, then run:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application**
   ```bash
   streamlit run app.py
   ```

## 📁 Usage
- Upload a historical sales dataset containing `SKU`, `Base_Price`, `Discount_Pct`, `Volume_Sold`, and `Unit_Cost`. 
- Adjust the max discount limits, select an SKU, and view the optimal recommended discount.
- Compare multiple scenarios interactively!
