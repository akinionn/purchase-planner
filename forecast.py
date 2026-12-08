import math


def forecast_demand(total_sales, history_days=30,
                    forecast_days=14):
    daily_demand = total_sales / history_days

    return math.ceil(daily_demand * forecast_days)


def recommend_purchase(predicted_demand,
                       current_stock, safety_stock):
    return max(
        0,
        predicted_demand + safety_stock - current_stock
    )