"""Perhitungan safety stock dan reorder point (policy s, S) untuk stok darah."""
import numpy as np


def compute_policy(demand, lead_time_days=1, review_days=1, service_level=0.95):
    d = np.asarray(demand, dtype=float)
    mu, sigma = float(d.mean()), float(d.std(ddof=1))
    z = {0.90: 1.2816, 0.95: 1.6449, 0.975: 1.96, 0.99: 2.3263}.get(service_level, 1.6449)
    safety = z * sigma * np.sqrt(lead_time_days)
    rop = mu * lead_time_days + safety
    order_up_to = mu * (lead_time_days + review_days) + z * sigma * np.sqrt(lead_time_days + review_days)
    return {"mean_daily": round(mu, 2), "std_daily": round(sigma, 2), "safety_stock": round(float(safety), 1),
            "reorder_point": round(float(rop), 1), "order_up_to": round(float(order_up_to), 1),
            "lead_time_days": lead_time_days, "service_level": service_level}


if __name__ == "__main__":
    import pandas as pd
    from pathlib import Path
    df = pd.read_csv(Path(__file__).resolve().parents[1] / "data/blood_demand_by_type.csv")
    for t, g in df.groupby("blood_type"):
        print(t, compute_policy(g["demand_units"]))
