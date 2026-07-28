import numpy as np

def simulate_promo(discount_pct, base_price, unit_cost, baseline_volume, ped, fixed_promo_cost=0):
    """
    Simulates the outcome of a given promo discount.
    """
    discount_decimal = discount_pct / 100.0
    new_price = base_price * (1 - discount_decimal)
    
    volume_lift_pct = discount_pct * abs(ped)
    new_volume = baseline_volume * (1 + volume_lift_pct / 100.0)
    
    revenue = new_volume * new_price
    margin_per_unit = new_price - unit_cost
    cogs = new_volume * unit_cost
    net_profit = revenue - cogs - fixed_promo_cost
    
    baseline_revenue = base_price * baseline_volume
    baseline_profit = (base_price - unit_cost) * baseline_volume
    
    return {
        'discount_pct': discount_pct,
        'new_price': new_price,
        'new_volume': new_volume,
        'volume_lift_pct': volume_lift_pct,
        'revenue': revenue,
        'revenue_lift': revenue - baseline_revenue,
        'net_profit': net_profit,
        'profit_lift': net_profit - baseline_profit,
        'margin_per_unit': margin_per_unit
    }

def generate_profit_curve(base_price, unit_cost, baseline_volume, ped, max_discount=50, steps=50):
    """
    Generates data points for the profit curve visualization.
    """
    discounts = np.linspace(0, max_discount, steps)
    profits = []
    volumes = []
    
    for d in discounts:
        sim = simulate_promo(d, base_price, unit_cost, baseline_volume, ped)
        profits.append(sim['net_profit'])
        volumes.append(sim['new_volume'])
        
    return discounts, profits, volumes
