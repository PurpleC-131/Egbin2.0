import CoolProp.CoolProp as CP

W = 'water'
T0 = 273.15   # C to K

def expand(p_in, h_in, s_in, p_out, eta):
    h_s = CP.PropsSI('H', 'P', p_out, 'S', s_in, W)   # ideal outlet
    return h_in - eta * (h_in - h_s)                  # real outlet

def run_unit(P_ms=135e5, T_ms=538, P_reh=28e5, T_reh=538,
             P_cond=0.10e5, eta_hp=0.87, eta_lp=0.86,
             eta_pump=0.85, gross_mw=220):
    # State 1: main steam
    h1 = CP.PropsSI('H', 'P', P_ms, 'T', T_ms + T0, W)
    s1 = CP.PropsSI('S', 'P', P_ms, 'T', T_ms + T0, W)
    # State 2: HP exhaust
    h2 = expand(P_ms, h1, s1, P_reh, eta_hp)
    # State 3: hot reheat
    h3 = CP.PropsSI('H', 'P', P_reh, 'T', T_reh + T0, W)
    s3 = CP.PropsSI('S', 'P', P_reh, 'T', T_reh + T0, W)
    # State 4: IP/LP exhaust
    h4 = expand(P_reh, h3, s3, P_cond, eta_lp)
    # State 5 and 6: condenser outlet, pump outlet
    h5 = CP.PropsSI('H', 'P', P_cond, 'Q', 0, W)
    v5 = 1 / CP.PropsSI('D', 'P', P_cond, 'Q', 0, W)
    h6 = h5 + v5 * (P_ms - P_cond) / eta_pump

    w_turb = (h1 - h2) + (h3 - h4)
    q_in = (h1 - h6) + (h3 - h2)
    w_pump = h6 - h5

    m = gross_mw * 1e6 / w_turb
    eta = (w_turb - w_pump) / q_in

    return {
        "steam_flow_kg_s": round(m, 1),
        "net_MW": round(m * (w_turb - w_pump) / 1e6, 1),
        "heat_input_MWth": round(m * q_in / 1e6, 1),
        "efficiency_%": round(eta * 100, 2),
        "heat_rate_kJ_kWh": round(3600 / eta),
        "exhaust_dryness": round(CP.PropsSI('Q', 'P', P_cond, 'H', h4, W), 3),
        "hp_exhaust_C": round(CP.PropsSI('T', 'P', P_reh, 'H', h2, W) - T0, 1),
    }

if __name__ == "__main__":
    for k, v in run_unit().items():
        print(k, v)