import numpy as np
import pandas as pd
from unit_model_regen import run_unit_regen

def simulate(hours=48, fault="none", fault_start=24, seed=1):
    rng = np.random.default_rng(seed)
    rows = []
    for h in range(hours):
        load = float(np.clip(190 + 30 * np.sin(2 * np.pi * (h - 6) / 24), 120, 220))
        amb = 28 + 5 * np.sin(2 * np.pi * (h - 9) / 24)
        p_cond = (0.08 + 0.0015 * (amb - 25)) * 1e5
        eta_hp = 0.87

        if fault != "none" and h >= fault_start:
            k = (h - fault_start) / max(hours - fault_start, 1)
            if fault == "condenser_fouling":
                p_cond *= 1 + 0.6 * k
            elif fault == "hp_wear":
                eta_hp -= 0.08 * k

        r = run_unit_regen(P_cond=p_cond, eta_hp=eta_hp, gross_mw=load)
        rows.append({
            "hour": h,
            "load_MW": load,
            "ambient_C": amb,
            "cond_pressure_bar": p_cond / 1e5 + rng.normal(0, 0.002),
            "steam_flow": r["steam_flow_kg_s"] + rng.normal(0, 0.5),
            "efficiency": r["plant_efficiency_%"] + rng.normal(0, 0.05),
            "hp_exhaust_C": r["hp_exhaust_C"] + rng.normal(0, 0.5),
            "dryness": r["exhaust_dryness"],
        })
    return pd.DataFrame(rows)

if __name__ == "__main__":
    print(simulate(hours=6).round(3))
    print(simulate(hours=48, fault="hp_wear").tail(3).round(3))