from scipy.optimize import minimize_scalar

def profit_function(discount_pct, base_price, unit_cost, baseline_volume, ped, fixed_promo_cost=0):
    """
    Objective function to maximize (we return negative profit for minimization).
    """
    discount_decimal = discount_pct / 100.0
    new_price = base_price * (1 - discount_decimal)
    
    volume_lift_pct = discount_pct * abs(ped)
    new_volume = baseline_volume * (1 + volume_lift_pct / 100.0)
    
    revenue = new_volume * new_price
    cogs = new_volume * unit_cost
    net_profit = revenue - cogs - fixed_promo_cost
    
    return -net_profit

def find_optimal_discount(base_price, unit_cost, baseline_volume, ped, max_discount=50):
    """
    Finds the discount percentage that maximizes profit using scipy.
    """
    res = minimize_scalar(
        profit_function,
        bounds=(0, max_discount),
        args=(base_price, unit_cost, baseline_volume, ped),
        method='bounded'
    )
    
    return {
        'optimal_discount_pct': res.x,
        'expected_profit': -res.fun
    }
