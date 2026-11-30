# Egbin unit digital twin

A working digital twin of a typical 220 MW reheat steam unit of the kind installed at Egbin Power
Station, Nigeria. It combines a thermodynamic model, a 3D plant view, a fault detector and a fuel
gas header control loop in one Streamlit app.

> **Scope.** This is a twin of a typical 220 MW reheat unit built from published and design data, not
> a validated copy of Egbin. The numbers are plausible, not certified. Do not use it for operations
> or safety decisions, and get written approval from Egbin before using real plant data or publishing
> plant-specific figures.

## What it does

| Tab | What it shows |
|---|---|
| **What-if** | Load, condenser pressure, reheat temperature and HP efficiency sliders. Updates plant efficiency, heat rate, steam flow and exhaust dryness live. |
| **Monitor and faults** | 72-hour synthetic trend with an injectable condenser fouling or HP wear fault. An Isolation Forest flags abnormal readings. |
| **Gas pressure control** | PI control of the fuel gas header pressure after a step in burner demand, with valve opening and anti-windup. |
| **3D unit** | Interactive three.js model of the boiler, turbine, generator, condenser and feed train, driven by the same model outputs. Rotate, zoom, cut away casings, watch the rotor and steam flows change with load. |

## Physics

`unit_model_regen.py` models a single reheat Rankine cycle with one closed HP heater, an open
deaerator and one closed LP heater. Steam properties come from CoolProp. It solves the heater mass
and energy balances, returns bleed fractions, feedwater temperature, cycle and plant efficiency, heat
rate, exhaust dryness and an energy balance error used by the tests.

`unit_model.py` keeps the simpler cycle (no feed heating) for comparison.

## Files

```
app.py                Streamlit dashboard, four tabs
unit_model_regen.py   reheat cycle with regenerative feed heating
unit_model.py         simple reheat cycle, no feed heating
simulator.py          synthetic operating data with fault injection
analytics.py          Isolation Forest detector trained on healthy data
gas_header.py         PI loop for fuel gas header pressure
twin_bridge.py        builds the JSON payload and injects it into the 3D page
unit_3d.html          three.js unit model, data injected at the <!--DATA--> marker
test_model.py         energy balance, condenser, reheat and consistency tests
requirements.txt
```

## Run it

```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS or Linux
pip install -r requirements.txt
streamlit run app.py
```

Open the URL Streamlit prints (usually http://localhost:8501).

The 3D tab loads three.js from a CDN, so it needs a network connection the first time. If you open
`unit_3d.html` directly, it renders with its built-in defaults; inside the app, `twin_bridge.py`
injects the live model output at the `<!--DATA-->` marker.

## Tests

```bash
pip install pytest
pytest -q
```

The tests check that the cycle energy balance closes to better than 0.01%, that a hotter condenser
lowers efficiency, that colder reheat makes the exhaust wetter, that the simulator and the what-if
tab use the same physics, and that the 3D payload flags wet exhaust and injects into the page.

## Data caution

Plant-specific design figures are deliberately kept out of this repository. The model defaults and
the 3D page use published typical values for a 220 MW reheat unit. If you add real Egbin data, keep
it in a private file or a private repository and check you have permission to use it.

## Not affiliated

Independent engineering prototype. Not affiliated with or endorsed by Egbin Power Plc, Sahara Group
or KEPCO.
