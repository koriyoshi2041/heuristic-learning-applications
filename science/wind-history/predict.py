"""Apply the ten-day rule to a component at any site."""
from statistics import mean

def forecast(target_climatology, anomalies):
    """Use 56 six-hourly anomalies ending at the forecast issue time."""
    if len(anomalies) != 56:
        raise ValueError("14 days of six-hourly anomalies needed")
    return target_climatology + 0.10 * mean(anomalies)
