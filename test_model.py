from unit_model_regen import run_unit_regen
from simulator import simulate

def test_energy_balance_closes():
    # Heat in + pump work must equal turbine work + heat rejected. Any error means a bug.
    for kwargs in [{}, {"P_cond": 0.15e5}, {"eta_hp": 0.75}, {"T_reh": 500}]:
        r = run_unit_regen(**kwargs)
        assert abs(r["energy_balance_error_%"]) < 0.01

def test_hotter_condenser_lowers_efficiency():
    good = run_unit_regen(P_cond=0.08e5)["plant_efficiency_%"]
    bad = run_unit_regen(P_cond=0.15e5)["plant_efficiency_%"]
    assert bad < good

def test_colder_reheat_makes_exhaust_wetter():
    hot = run_unit_regen(T_reh=538)["exhaust_dryness"]
    cold = run_unit_regen(T_reh=450)["exhaust_dryness"]
    assert cold < hot

def test_simulator_matches_whatif_model():
    # Guards the old bug: simulator and dashboard must use the same physics.
    df = simulate(hours=24, seed=5)
    row = df.iloc[0]
    expected = run_unit_regen(P_cond=(0.08 + 0.0015 * (row.ambient_C - 25)) * 1e5,
                              gross_mw=row.load_MW)["plant_efficiency_%"]
    assert abs(row.efficiency - expected) < 0.3   # noise only

def test_bridge_flags_wet_exhaust_and_injects_data():
    from twin_bridge import twin_payload, render_3d
    ok = twin_payload()
    bad = twin_payload(T_reh=340)
    assert "iplp" not in ok["alerts"] and "iplp" in bad["alerts"]
    html = render_3d(bad)
    assert "window.TWIN_DATA=" in html and '"iplp"' in html