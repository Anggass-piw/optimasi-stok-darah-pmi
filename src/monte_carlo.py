"""Simulasi Monte Carlo kebijakan (s, S) stok darah per golongan darah."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from perishable_inventory import BloodInventory
from reorder_point import compute_policy

ROOT = Path(__file__).resolve().parents[1]


def run_policy(demand_test, policy, shelf_life=35, lead_time=1, seed=0, initial_qty=None):
    rng = np.random.default_rng(seed)
    inv = BloodInventory(shelf_life=shelf_life, initial_age=5,
                         initial_qty=policy["order_up_to"] if initial_qty is None else initial_qty)
    pipeline = lead_time * [0.0]
    orders, served_total, demand_total, expired_total, stockout_days = 0.0, 0.0, 0.0, 0.0, 0
    inventory_path, demand_path = [], []
    for demand in demand_test:
        # kedatangan order dari lead time sebelumnya
        inv.receive(pipeline.pop(0)); pipeline.append(0.0)
        expired_total += inv.age_one_day()
        served = inv.issue(demand)
        if served < demand:
            stockout_days += 1
        position = inv.on_hand() + sum(pipeline)
        if position <= policy["reorder_point"]:
            order = max(0.0, policy["order_up_to"] - position)
            orders += order; pipeline[-1] += order
        served_total += served; demand_total += demand
        inventory_path.append(inv.on_hand()); demand_path.append(demand)
    return {"fill_rate_pct": round(100 * served_total / demand_total, 2), "stockout_days": stockout_days,
            "wastage_units": round(expired_total, 1), "wastage_pct_of_supply": round(100 * expired_total / (served_total + expired_total), 2),
            "total_demand": round(demand_total, 0), "inventory": inventory_path, "demand": demand_path}


def evaluate_types():
    df = pd.read_csv(ROOT / "data/blood_demand_by_type.csv", parse_dates=["date"])
    results = {}
    for t, g in df.groupby("blood_type"):
        g = g.sort_values("date")
        split = int(len(g) * 0.7)
        train, test = g["demand_units"].iloc[:split].to_numpy(), g["demand_units"].iloc[split:].to_numpy()
        policy = compute_policy(train)
        res = run_policy(test, policy, seed=42, initial_qty=policy["order_up_to"])
        naive = {"reorder_point": 0.0, "order_up_to": float(train.mean())}
        res_naive = run_policy(test, naive, seed=42, initial_qty=policy["order_up_to"])
        results[t] = {"policy": policy, "sS": res, "fixed": res_naive}
    return results


def make_plot(results, out=ROOT / "stok_darah.png"):
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
    types = list(results)
    x = np.arange(len(types)); w = 0.35
    axes[0].bar(x - w / 2, [results[t]["sS"]["fill_rate_pct"] for t in types], w, label="kebijakan (s,S)", color="#1565c0")
    axes[0].bar(x + w / 2, [results[t]["fixed"]["fill_rate_pct"] for t in types], w, label="order tetap", color="#90a4ae")
    axes[0].set_xticks(x); axes[0].set_xticklabels(types); axes[0].set_ylabel("Fill rate (%)"); axes[0].set_title("Fill rate per golongan darah"); axes[0].legend()
    axes[1].bar(x - w / 2, [results[t]["sS"]["wastage_units"] for t in types], w, label="kebijakan (s,S)", color="#c62828")
    axes[1].bar(x + w / 2, [results[t]["fixed"]["wastage_units"] for t in types], w, label="order tetap", color="#ef9a9a")
    axes[1].set_xticks(x); axes[1].set_xticklabels(types); axes[1].set_ylabel("Unit kedaluwarsa"); axes[1].set_title("Wastage per golongan darah"); axes[1].legend()
    for ax in axes:
        ax.grid(alpha=0.3, axis="y")
    fig.tight_layout(); fig.savefig(out, dpi=120); plt.close(fig)
    return out


if __name__ == "__main__":
    results = evaluate_types()
    for t, r in results.items():
        print(f"{t}: (s,S) fill {r['sS']['fill_rate_pct']}%, wastage {r['sS']['wastage_units']} | tetap fill {r['fixed']['fill_rate_pct']}%, wastage {r['fixed']['wastage_units']}")
    print("grafik:", make_plot(results))
