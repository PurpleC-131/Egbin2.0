import CoolProp.CoolProp as CP

W = 'water'
T0 = 273.15

def h_pt(p, t_c):  return CP.PropsSI('H', 'P', p, 'T', t_c + T0, W)
def h_sat_liq(p):  return CP.PropsSI('H', 'P', p, 'Q', 0, W)
def t_sat_c(p):    return CP.PropsSI('T', 'P', p, 'Q', 0, W) - T0

def expand(p_in, h_in, s_in, p_out, eta):
    h_s = CP.PropsSI('H', 'P', p_out, 'S', s_in, W)
    return h_in - eta * (h_in - h_s)

def s_ph(p, h):    return CP.PropsSI('S', 'P', p, 'H', h, W)

def run_unit_regen(P_ms=135e5, T_ms=538, P_reh=28e5, T_reh=538,
                   P_cond=0.10e5, P_da=7e5, P_lp=1.5e5, P_cep=15e5,
                   eta_hp=0.87, eta_lp=0.86, eta_pump=0.85,
                   ttd=3.0, eta_boiler=0.88, eta_gen=0.985, aux=0.05,
                   gross_mw=220):
    # Turbine states
    h1 = h_pt(P_ms, T_ms); s1 = CP.PropsSI('S', 'P', P_ms, 'T', T_ms + T0, W)
    h2 = expand(P_ms, h1, s1, P_reh, eta_hp)                 # HP exhaust (HP heater bleed)
    h3 = h_pt(P_reh, T_reh); s3 = CP.PropsSI('S', 'P', P_reh, 'T', T_reh + T0, W)
    ha = expand(P_reh, h3, s3, P_da, eta_lp); sa = s_ph(P_da, ha)    # deaerator bleed
    hb = expand(P_da, ha, sa, P_lp, eta_lp);  sb = s_ph(P_lp, hb)    # LP heater bleed
    h4 = expand(P_lp, hb, sb, P_cond, eta_lp)                         # condenser exhaust

    # Condensate side
    h5 = h_sat_liq(P_cond)
    v5 = 1 / CP.PropsSI('D', 'P', P_cond, 'Q', 0, W)
    h_cep = h5 + v5 * (P_cep - P_cond) / eta_pump
    h_lp_out = h_pt(P_cep, t_sat_c(P_lp) - ttd)

    # Deaerator outlet and boiler feed pump
    h_da = h_sat_liq(P_da)
    v_da = 1 / CP.PropsSI('D', 'P', P_da, 'Q', 0, W)
    h_bfp = h_da + v_da * (P_ms - P_da) / eta_pump

    # HP heater (closed): drain cascades to deaerator
    hd1 = h_sat_liq(P_reh)
    h_fw = h_pt(P_ms, t_sat_c(P_reh) - ttd)
    y1 = (h_fw - h_bfp) / (h2 - hd1)

    # Deaerator (open heater) mass and energy balance
    y2 = (h_da - (1 - y1) * h_lp_out - y1 * hd1) / (ha - h_lp_out)

    # LP heater (closed): drain goes to condenser
    mc = 1 - y1 - y2
    hd3 = h_sat_liq(P_lp)
    y3 = mc * (h_lp_out - h_cep) / (hb - hd3)

    # Work and heat per kg of boiler steam
    w_turb = ((h1 - h2) + (1 - y1) * (h3 - ha)
              + (1 - y1 - y2) * (ha - hb) + (1 - y1 - y2 - y3) * (hb - h4))
    w_pumps = mc * (h_cep - h5) + (h_bfp - h_da)
    q_in = (h1 - h_fw) + (1 - y1) * (h3 - h2)

    eta_cycle = (w_turb - w_pumps) / q_in
    q_cond = (1 - y1 - y2 - y3) * (h4 - h5) + y3 * (hd3 - h5)
    balance_err = (q_in + w_pumps - w_turb - q_cond) / q_in * 100
    eta_plant = eta_cycle * eta_boiler * eta_gen * (1 - aux)

    m = gross_mw * 1e6 / (w_turb * eta_gen)       # boiler steam flow, kg/s
    return {
        "steam_flow_kg_s": round(m, 1),
        "bleed_HP_heater_%": round(y1 * 100, 1),
        "bleed_deaerator_%": round(y2 * 100, 1),
        "bleed_LP_heater_%": round(y3 * 100, 1),
        "feedwater_temp_C": round(t_sat_c(P_reh) - ttd, 1),
        "cycle_efficiency_%": round(eta_cycle * 100, 2),
        "plant_efficiency_%": round(eta_plant * 100, 2),
        "heat_rate_kJ_kWh": round(3600 / eta_plant),
        "exhaust_dryness": round(CP.PropsSI('Q', 'P', P_cond, 'H', h4, W), 3),
        "hp_exhaust_C": round(CP.PropsSI('T', 'P', P_reh, 'H', h2, W) - T0, 1),
        "energy_balance_error_%": round(balance_err, 6),
    }

if __name__ == "__main__":
    for k, v in run_unit_regen().items():
        print(k, v)
    print("--- condenser 0.15 bar ---")
    print(run_unit_regen(P_cond=0.15e5)["plant_efficiency_%"])