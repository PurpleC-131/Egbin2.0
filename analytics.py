from sklearn.ensemble import IsolationForest
from simulator import simulate

FEATURES = ["load_MW", "ambient_C", "cond_pressure_bar",
            "steam_flow", "efficiency", "hp_exhaust_C"]

def train_detector():
    healthy = simulate(hours=24 * 7, fault="none", seed=2)
    model = IsolationForest(contamination=0.01, random_state=0)
    model.fit(healthy[FEATURES])
    return model

def flag(model, df):
    df = df.copy()
    df["anomaly"] = model.predict(df[FEATURES]) == -1
    return df

if __name__ == "__main__":
    m = train_detector()
    for f in ["none", "condenser_fouling", "hp_wear"]:
        d = flag(m, simulate(hours=72, fault=f, fault_start=36))
        print(f, "anomalies:", int(d["anomaly"].sum()))