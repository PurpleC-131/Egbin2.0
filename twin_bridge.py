import json
from pathlib import Path
from unit_model_regen import run_unit_regen

LHV = 47e6   # J/kg, typical natural gas (assumed)
HTML = Path(__file__).with_name("unit_3d.html")

def twin_payload(load=220, p_cond_bar=0.10, eta_hp=0.87, T_reh=538):
    r = run_unit_regen(P_cond=p_cond_bar * 1e5, eta_hp=eta_hp, T_reh=T_reh, gross_mw=load)
    alerts = {}
    if r["exhaust_dryness"] < 0.88:
        alerts["iplp"] = (f"Wet exhaust. Dryness {r['exhaust_dryness']:.3f} is below 0.88, "
                          "so blades risk erosion. Raise the reheat temperature.")
    if p_cond_bar >= 0.13:
        alerts["cond"] = (f"High back pressure at {p_cond_bar:.2f} bar. "
                          "Efficiency falls. Check cooling water and tube fouling.")
    if eta_hp <= 0.82:
        alerts["hp"] = (f"HP efficiency is low at {eta_hp:.2f}. Exhaust runs hotter "
                        "and more steam and fuel are needed for the same MW.")
    return {
        "load_MW": load, "p_cond_bar": p_cond_bar, "eta_hp": eta_hp, "T_reh": T_reh,
        "steam_flow": r["steam_flow_kg_s"],
        "y_hp": r["bleed_HP_heater_%"], "y_da": r["bleed_deaerator_%"], "y_lp": r["bleed_LP_heater_%"],
        "fw_temp": r["feedwater_temp_C"], "plant_eff": r["plant_efficiency_%"],
        "heat_rate": r["heat_rate_kJ_kWh"], "dryness": r["exhaust_dryness"],
        "hp_exhaust_C": r["hp_exhaust_C"],
        "gas_kg_s": round(load * 1e6 / (r["plant_efficiency_%"] / 100) / LHV, 2),
        "alerts": alerts,
    }

def render_3d(payload):
    html = HTML.read_text(encoding="utf-8")
    return html.replace("<!--DATA-->", "<script>window.TWIN_DATA=" + json.dumps(payload) + ";</script>")