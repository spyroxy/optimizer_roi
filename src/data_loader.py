import pandas as pd
import numpy as np
from scipy.stats import linregress

def load_data(filepath):
    df = pd.read_csv(filepath)
    if 'Discount_Pct' in df.columns and 'Base_Price' in df.columns:
        df['Price'] = df['Base_Price'] * (1 - df['Discount_Pct'] / 100)
    return df

def calculate_ped(df):
    """
    Calculates Price Elasticity of Demand (PED) for each SKU using log-log regression.
    """
    ped_results = {}
    for sku in df['SKU'].unique():
        sku_df = df[df['SKU'] == sku].copy()
        if len(sku_df) > 2:
            sku_df = sku_df[(sku_df['Volume_Sold'] > 0) & (sku_df['Price'] > 0)]
            if len(sku_df) > 2:
                log_q = np.log(sku_df['Volume_Sold'])
                log_p = np.log(sku_df['Price'])
                slope, intercept, r_value, p_value, std_err = linregress(log_p, log_q)
                ped_results[sku] = slope
            else:
                ped_results[sku] = -1.5
        else:
            ped_results[sku] = -1.5
            
    return ped_results

def get_sku_baseline(df, sku):
    """
    Gets baseline metrics (0% discount or lowest discount) for a SKU.
    """
    sku_df = df[df['SKU'] == sku]
    baseline_row = sku_df.loc[sku_df['Discount_Pct'].idxmin()]
    return {
        'Base_Price': baseline_row['Base_Price'],
        'Unit_Cost': baseline_row['Unit_Cost'],
        'Baseline_Volume': baseline_row['Volume_Sold']
    }


