import numpy as np
import pandas as pd

def run_gas_loop(kp=0.5, ki=0.1, sp=20.0, t_end=120, dt=0.1,
                 step_time=20, d_before=9.0, d_after=12.0,
                 p_up=30.0, cv=6.0, vol=50.0):
    rt = 150000.0               # R*T for natural gas, J/kg (assumed)
    k_p = rt / vol / 1e5        # bar/s per kg/s of imbalance
    p = sp
    u0 = d_before / (cv * np.sqrt(p_up - sp))   # valve position that balances start demand
    integ = 0.0
    rows = []
    for i in range(int(t_end / dt)):
        t = i * dt
        demand = d_before if t < step_time else d_after
        e = sp - p                      # error: setpoint minus measured
        integ += e * dt
        u = u0 + kp * e + ki * integ    # PI output
        pos = min(max(u, 0.0), 1.0)
        if pos != u:                    # anti-windup: stop integrating when saturated
            integ -= e * dt
        m_in = cv * pos * np.sqrt(max(p_up - p, 0.0))
        p += k_p * (m_in - demand) * dt
        rows.append({"time_s": round(t, 1), "pressure_bar": p,
                     "valve_pct": pos * 100, "demand_kg_s": demand})
    return pd.DataFrame(rows)

if __name__ == "__main__":
    df = run_gas_loop()
    after = df[df.time_s >= 20]
    print("Lowest pressure (bar):", round(after.pressure_bar.min(), 3))
    off = after[(after.pressure_bar - 20).abs() > 0.05]
    print("Settled within 0.05 bar at (s):", off.time_s.max() if len(off) else 20)
    print("Final valve opening %:", round(df.valve_pct.iloc[-1], 1))