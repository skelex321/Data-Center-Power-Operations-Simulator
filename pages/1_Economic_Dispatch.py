
from dispatch_engine import (
    simulate_dispatch,
    validate_dispatch,
    HOURS_PER_PERIOD
)

import matplotlib.pyplot as plt
import streamlit as st

# ============================================
# DATA CENTER ECONOMIC DISPATCH DASHBOARD
# Phase 9: Interactive Power Optimization
# ============================================

st.set_page_config(
    page_title="Economic Dispatch",
    page_icon="⚡",
    layout="wide"
)


def plot_dispatch(results):
    hours = results["hours"]

    fig, axes = plt.subplots(
        3, 1, figsize=(12, 10),
        sharex=True
    )

    # Graph 1: Power generation
    axes[0].bar(
        hours,
        results["grid"],
        label="Utility Grid"
    )

    axes[0].bar(
        hours,
        results["generator"],
        bottom=results["grid"],
        label="On-Site Generation"
    )

    axes[0].set_title(
        "Optimized Data Center Power Dispatch"
    )
    axes[0].set_ylabel("Power (MW)")
    axes[0].legend()
    axes[0].grid(axis="y", alpha=0.3)

    # Graph 2: Electricity prices
    axes[1].plot(
        hours,
        results["prices"],
        marker="o",
        color="royalblue"
    )

    axes[1].set_title(
        "Hourly Grid Electricity Price"
    )
    axes[1].set_ylabel("Price ($/MWh)")
    axes[1].grid(True)

    # Graph 3: Operating cost comparison
    axes[2].plot(
        hours,
        results["grid_only_cost"],
        marker="o",
        label="Grid Only"
    )

    axes[2].plot(
        hours,
        results["optimized_cost"],
        marker="s",
        label="Optimized Dispatch"
    )

    axes[2].set_title(
        "Hourly Operating Cost Comparison"
    )
    axes[2].set_xlabel("Hour of Day")
    axes[2].set_ylabel("Hourly Cost ($)")
    axes[2].legend()
    axes[2].grid(True)

    axes[2].set_xticks(hours[::2])

    plt.tight_layout()
    return fig


# ============================================
# STREAMLIT DASHBOARD
# ============================================

st.title("⚡ Data Center Economic Dispatch")

st.caption(
    "Power Operations | Generation Optimization "
    "| Electricity Cost Analysis"
)

st.info(
    "Educational planning model using illustrative "
    "demand, prices, and generation costs."
)

# Sidebar controls
st.sidebar.header("Economic Dispatch Settings")

demand_scale = st.sidebar.slider(
    "Demand Multiplier",
    min_value=0.5,
    max_value=2.0,
    value=1.0,
    step=0.1
)

grid_capacity = st.sidebar.slider(
    "Grid Capacity (MW)",
    min_value=5.0,
    max_value=20.0,
    value=10.0,
    step=0.5
)

generator_capacity = st.sidebar.slider(
    "Generator Capacity (MW)",
    min_value=0.0,
    max_value=12.0,
    value=6.0,
    step=0.5
)

generator_enabled = st.sidebar.checkbox(
    "Allow Economic Generator Dispatch",
    value=True
)

a = st.sidebar.slider(
    "Generator Quadratic Cost Coefficient (a)",
    min_value=0.0,
    max_value=20.0,
    value=5.0,
    step=0.5
)

b = st.sidebar.slider(
    "Generator Linear Cost Coefficient (b)",
    min_value=20.0,
    max_value=150.0,
    value=65.0,
    step=5.0
)

st.sidebar.markdown(
    "Generator cost: C(P) = aP² + bP ($/hour)"
)

# Run optimization
results = simulate_dispatch(
    demand_scale,
    generator_capacity,
    grid_capacity,
    a,
    b,
    generator_enabled
)

if results is None:
    st.error(
        "Insufficient power generation capacity. "
        "Increase grid or generator capacity, "
        "or reduce demand."
    )
    st.stop()

# Calculate financial results
grid_only_total = sum(
    results["grid_only_cost"]
)

optimized_total = sum(
    results["optimized_cost"]
)

savings = grid_only_total - optimized_total

savings_percent = (
    savings / grid_only_total * 100
    if grid_only_total > 0 else 0
)

generator_energy = sum(
    results["generator"]
) * HOURS_PER_PERIOD

grid_energy = sum(
    results["grid"]
) * HOURS_PER_PERIOD

# Display metrics
st.subheader("Daily Operating Performance")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Grid-Only Cost",
    f"${grid_only_total:,.2f}"
)

col2.metric(
    "Optimized Cost",
    f"${optimized_total:,.2f}"
)

col3.metric(
    "Modeled Savings",
    f"${savings:,.2f}"
)

col4.metric(
    "Cost Reduction",
    f"{savings_percent:.2f}%"
)

# Dispatch charts
st.subheader("Power Operations Analysis")

fig = plot_dispatch(results)
st.pyplot(fig)
plt.close(fig)

# Energy supply metrics
st.subheader("Energy Supply Summary")

c1, c2 = st.columns(2)

c1.metric(
    "Grid Energy Purchased",
    f"{grid_energy:.2f} MWh"
)

c2.metric(
    "Generator Energy Produced",
    f"{generator_energy:.2f} MWh"
)

# Dispatch table
st.subheader("Hourly Dispatch Schedule")

dispatch_table = []

for i in range(len(results["hours"])):
    dispatch_table.append({
        "Hour": results["hours"][i],
        "Demand (MW)": round(
            results["demand"][i], 2
        ),
        "Grid (MW)": round(
            results["grid"][i], 2
        ),
        "Generator (MW)": round(
            results["generator"][i], 2
        ),
        "Price ($/MWh)": results["prices"][i],
        "Optimized Cost ($)": round(
            results["optimized_cost"][i], 2
        )
    })

st.dataframe(
    dispatch_table,
    width="stretch",
    hide_index=True
)

# Validation
st.subheader("Engineering Validation")

power_balance_valid = validate_dispatch(
    results,
    grid_capacity,
    generator_capacity
)

if power_balance_valid:
    st.success(
        "Power balance verified for all 24 hours."
    )
else:
    st.error("Power balance validation failed.")

st.caption(
    "Simplified convex economic dispatch model. "
    "Assumes one-hour intervals, no transmission "
    "losses, startup costs, ramp-rate restrictions, "
    "minimum generation levels, or fuel constraints. "
    "The grid-only cost comparison assumes sufficient "
    "grid capacity. On-site generation must be "
    "permitted for economic operation."
)
