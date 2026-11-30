import streamlit as st
from simulator import simulate
from analytics import train_detector, flag
from unit_model_regen import run_unit_regen
from gas_header import run_gas_loop
import streamlit.components.v1 as components
from twin_bridge import twin_payload, render_3d

st.set_page_config(page_title="Egbin Unit Twin", layout="wide")
st.title("Egbin Unit Digital Twin (typical 220MW reheat unit)")

@st.cache_resource
def get_model():
    return train_detector()

tab1, tab2, tab3, tab4 = st.tabs(["What-if", "Monitor and faults", "Gas pressure control", "3D unit"])

with tab1:
    load = st.slider("Gross load (MW)", 100, 220, 220)
    pcond = st.slider("Condenser pressure (bar)", 0.05, 0.30, 0.10)
    treh = st.slider("Reheat temp (C)", 480, 565, 538)
    ehp = st.slider("HP turbine efficiency", 0.70, 0.90, 0.87)

    r = run_unit_regen(P_cond=pcond * 1e5, gross_mw=load, T_reh=treh, eta_hp=ehp)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Plant efficiency %", r["plant_efficiency_%"])
    c2.metric("Heat rate kJ/kWh", r["heat_rate_kJ_kWh"])
    c3.metric("Steam flow kg/s", r["steam_flow_kg_s"])
    c4.metric("Exhaust dryness", r["exhaust_dryness"])

with tab2:
    fault = st.selectbox("Inject fault", ["none", "condenser_fouling", "hp_wear"])
    df = flag(get_model(), simulate(hours=72, fault=fault, fault_start=36))
    n = int(df["anomaly"].sum())
    if n > 5:
        st.error(f"ALARM: {n} abnormal readings detected")
    else:
        st.success("Unit normal")
    d = df.set_index("hour")
    st.subheader("Efficiency %")
    st.line_chart(d["efficiency"])
    st.subheader("Condenser pressure (bar)")
    st.line_chart(d["cond_pressure_bar"])
    st.subheader("HP exhaust temperature (C)")
    st.line_chart(d["hp_exhaust_C"])
with tab3:
    kp = st.slider("Kp", 0.0, 3.0, 0.5)
    ki = st.slider("Ki", 0.0, 1.0, 0.1)
    g = run_gas_loop(kp=kp, ki=ki).set_index("time_s")
    st.subheader("Header pressure (bar)")
    st.line_chart(g["pressure_bar"])
    st.subheader("Valve opening (%)")
    st.line_chart(g["valve_pct"])
    st.subheader("Burner gas demand (kg/s)")
    st.line_chart(g["demand_kg_s"])
with tab4:
    c1, c2 = st.columns(2)
    load = c1.slider("Load (MW)", 100, 220, 220, key="l3d")
    pc = c1.slider("Condenser pressure (bar)", 0.05, 0.30, 0.10, key="p3d")
    ehp = c2.slider("HP turbine efficiency", 0.70, 0.90, 0.87, key="e3d")
    treh = c2.slider("Reheat temperature (C)", 300, 565, 538, key="t3d")
    components.html(render_3d(twin_payload(load, pc, ehp, treh)), height=760, scrolling=False)