
import math
import matplotlib.pyplot as plt
import streamlit as st
from backup_engine import simulate_system
# =============================================
# DATA CENTER POWER OPERATIONS DASHBOARD
# Phase 7: Interactive Reliability Simulation
# =============================================

st.set_page_config(
    page_title="Data Center Power Operations",
    page_icon="⚡",
    layout="wide"
)

# Electrical simulation settings
SAMPLE_RATE = 6000
FREQUENCY = 60.0
TIME_STEP = 0.05
UPS_EFFICIENCY = 0.95

# Utility event settings
SAG_START = 2.0
SAG_END = 2.7
OUTAGE_START = 3.0

SOURCE_CODES = {
    "NO POWER": 0,
    "UTILITY": 1,
    "UPS": 2,
    "GENERATOR": 3
}


def utility_voltage(time, outage_duration):
    """Simulated utility voltage in per unit."""

    outage_end = OUTAGE_START + outage_duration

    if SAG_START <= time < SAG_END:
        return 0.7

    if OUTAGE_START <= time < outage_end:
        return 0.0

    return 1.0


def calculate_rms(samples):
    """Calculate root mean square voltage."""

    return math.sqrt(
        sum(value ** 2 for value in samples)
        / len(samples)
    )


def classify_voltage(rms):
    """Classify voltage using demonstration thresholds."""

    if rms < 0.1:
        return "OUTAGE"

    if rms < 0.9:
        return "VOLTAGE SAG"

    return "NORMAL"



def create_graphs(results):
    """Generate the power operations graphs."""

    fig, axes = plt.subplots(
        4, 1, figsize=(13, 11), sharex=True
    )

    times = results["times"]
    step_times = results["step_times"]

    # Graph 1: Utility waveform
    axes[0].plot(
        times[::10],
        results["waveform"][::10],
        color="royalblue",
        linewidth=0.7
    )
    axes[0].set_title("Utility AC Voltage")
    axes[0].set_ylabel("Voltage (pu)")
    axes[0].grid(True)

    # Graph 2: RMS voltage
    axes[1].plot(
        step_times,
        results["rms"],
        color="darkgreen",
        linewidth=2
    )

    axes[1].axhline(
        0.9, color="orange", linestyle="--",
        label="Sag threshold"
    )
    axes[1].axhline(
        0.1, color="red", linestyle="--",
        label="Outage threshold"
    )

    axes[1].set_title("RMS Voltage Monitoring")
    axes[1].set_ylabel("RMS (pu)")
    axes[1].legend(loc="upper right")
    axes[1].grid(True)

    # Graph 3: UPS battery
    axes[2].plot(
        step_times,
        results["battery"],
        color="purple",
        linewidth=2
    )

    axes[2].axhline(
        20, color="orange", linestyle="--",
        label="Low battery"
    )
    axes[2].axhline(
        10, color="red", linestyle="--",
        label="Critical battery"
    )

    axes[2].set_title("UPS Battery State of Charge")
    axes[2].set_ylabel("Charge (%)")
    axes[2].set_ylim(-5, 105)
    axes[2].legend(loc="upper right")
    axes[2].grid(True)

    # Graph 4: Power source selection
    axes[3].step(
        step_times,
        results["sources"],
        where="post",
        color="teal",
        linewidth=2
    )

    axes[3].set_title("Critical Load Power Source")
    axes[3].set_ylabel("Source")
    axes[3].set_yticks([0, 1, 2, 3])
    axes[3].set_yticklabels([
        "NO POWER", "UTILITY", "UPS", "GENERATOR"
    ])
    axes[3].set_xlabel("Time (seconds)")
    axes[3].grid(True)

    plt.tight_layout()

    return fig


# =============================================
# STREAMLIT USER INTERFACE
# =============================================

st.title("⚡ Data Center Power Operations")
st.caption(
    "Interactive power quality and backup reliability simulation"
)

st.info(
    "Educational simulation using synthetic signals. "
    "No live Red Pitaya data or electrical equipment "
    "is being controlled."
)

# Sidebar controls
st.sidebar.header("System Configuration")

it_load = st.sidebar.slider(
    "IT Load (MW)",
    min_value=1.0,
    max_value=10.0,
    value=5.0,
    step=0.5
)

ups_capacity = st.sidebar.slider(
    "UPS Battery Capacity (kWh)",
    min_value=5,
    max_value=100,
    value=10,
    step=5
)

ups_power = st.sidebar.slider(
    "UPS Maximum Power (MW)",
    min_value=1.0,
    max_value=12.0,
    value=6.0,
    step=0.5
)

generator_available = st.sidebar.checkbox(
    "Generator Available",
    value=True
)

generator_delay = st.sidebar.slider(
    "Generator Startup Delay (seconds)",
    min_value=0.5,
    max_value=12.0,
    value=2.0,
    step=0.5
)

generator_capacity = st.sidebar.slider(
    "Generator Capacity (MW)",
    min_value=1.0,
    max_value=12.0,
    value=6.0,
    step=0.5
)

outage_duration = st.sidebar.slider(
    "Utility Outage Duration (seconds)",
    min_value=1.0,
    max_value=12.0,
    value=7.0,
    step=0.5
)

# Run the simulation
results = simulate_system(
    it_load_mw=it_load,
    ups_capacity_kwh=ups_capacity,
    ups_power_mw=ups_power,
    generator_delay=generator_delay,
    generator_capacity_mw=generator_capacity,
    generator_available=generator_available,
    outage_duration=outage_duration
)

# Dashboard metrics
st.subheader("System Performance")

col1, col2, col3, col4 = st.columns(4)

col1.metric("IT Load", f"{it_load:.1f} MW")
col2.metric(
    "UPS Runtime",
    f"{results['runtime']:.2f} s"
)
col3.metric(
    "Critical-Load Downtime",
    f"{results['downtime']:.2f} s"
)
col4.metric(
    "Simulated Availability",
    f"{results['availability']:.2f}%"
)

# Show warning when capacity is insufficient
if ups_power < it_load:
    st.warning(
        "UPS power rating is insufficient for the IT load."
    )

if generator_available and generator_capacity < it_load:
    st.warning(
        "Generator capacity is insufficient for the IT load."
    )

# Graphs
st.subheader("Electrical System Monitoring")

fig = create_graphs(results)
st.pyplot(fig)
plt.close(fig)

# Event log
st.subheader("System Event Log")

event_data = [
    {
        "Time (s)": round(time, 2),
        "Event": event
    }
    for time, event in results["events"]
]

st.dataframe(
    event_data,
    width="stretch",
    hide_index=True
)

# Final summary
st.subheader("Reliability Summary")

if results["downtime"] == 0:
    st.success(
        "Critical load remained supplied for the "
        "entire simulated period."
    )
else:
    st.error(
        f"Critical load experienced "
        f"{results['downtime']:.2f} seconds "
        f"of simulated downtime."
    )

st.caption(
    "Model assumptions: ideal transfer between sources, "
    "fixed IT load, no UPS recharge, and discrete "
    "0.05-second simulation intervals. Voltage "
    "thresholds are illustrative, not protection settings."
)
