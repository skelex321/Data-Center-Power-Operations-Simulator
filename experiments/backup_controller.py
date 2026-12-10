

import matplotlib.pyplot as plt

# ==========================================
# DATA CENTER BACKUP POWER SIMULATOR
# Phase 5: Reliability and Event Monitoring
# ==========================================

# System parameters
IT_LOAD_MW = 5.0
UPS_CAPACITY_MWH = 1.0
UPS_EFFICIENCY = 0.95

UTILITY_FAILURE_TIME = 5.0

# Simulation parameters
TIME_STEP = 0.1
TOTAL_TIME = 900.0

# Generator scenarios
SCENARIOS = {
    "Normal Generator Startup": 10.0,
    "Delayed Generator Startup": 120.0,
    "Generator Failure": None
}


def simulate_backup(scenario_name, generator_delay):
    times = []
    battery_levels = []
    power_sources = []
    load_supplied = []
    events = []

    battery_energy = UPS_CAPACITY_MWH

    previous_source = None
    warning_triggered = False
    critical_triggered = False

    steps = int(TOTAL_TIME / TIME_STEP) + 1

    for step in range(steps):
        time = step * TIME_STEP

        utility_available = time < UTILITY_FAILURE_TIME

        generator_ready = (
            generator_delay is not None
            and time >= UTILITY_FAILURE_TIME + generator_delay
        )

        # Determine which source supplies the load
        if utility_available:
            source = "UTILITY"
            supplied = True

        elif generator_ready:
            source = "GENERATOR"
            supplied = True

        elif battery_energy > 0:
            source = "UPS"

            energy_required = (
                IT_LOAD_MW * TIME_STEP
                / (3600.0 * UPS_EFFICIENCY)
            )

            battery_energy = max(
                0.0, battery_energy - energy_required
            )

            supplied = battery_energy > 0

        else:
            source = "NO POWER"
            supplied = False

        # Log source transitions
        if source != previous_source:
            events.append((time, f"Power source: {source}"))
            previous_source = source

        # Battery state of charge
        battery_percent = (
            battery_energy / UPS_CAPACITY_MWH * 100
        )

        # Low-battery warnings
        if battery_percent <= 20 and not warning_triggered:
            events.append((time, "WARNING: UPS battery below 20%"))
            warning_triggered = True

        if battery_percent <= 10 and not critical_triggered:
            events.append((time, "CRITICAL: UPS battery below 10%"))
            critical_triggered = True

        times.append(time)
        battery_levels.append(battery_percent)
        power_sources.append(source)
        load_supplied.append(int(supplied))

    return {
        "scenario": scenario_name,
        "times": times,
        "battery": battery_levels,
        "sources": power_sources,
        "load": load_supplied,
        "events": events
    }


def calculate_reliability(results):
    load = results["load"]

    # Time intervals are represented by samples,
    # except the final endpoint.
    outage_steps = sum(1 for value in load[:-1] if value == 0)
    downtime = outage_steps * TIME_STEP

    total_duration = TOTAL_TIME

    availability = (
        (total_duration - downtime)
        / total_duration * 100
    )

    return downtime, availability


def plot_results(results):
    times = results["times"]
    battery = results["battery"]
    load = results["load"]

    fig, axes = plt.subplots(
        2, 1, figsize=(12, 8), sharex=True
    )

    # UPS battery
    axes[0].plot(
        times, battery,
        color="royalblue", linewidth=2
    )

    axes[0].axhline(
        20, color="orange", linestyle="--",
        label="Low battery (20%)"
    )

    axes[0].axhline(
        10, color="red", linestyle="--",
        label="Critical battery (10%)"
    )

    axes[0].set_ylabel("Battery Charge (%)")
    axes[0].set_ylim(-5, 105)
    axes[0].set_title("UPS Battery State of Charge")
    axes[0].legend()
    axes[0].grid(True)

    # Load availability
    axes[1].step(
        times, load, where="post",
        color="darkgreen", linewidth=2
    )

    axes[1].set_ylabel("Critical Load Supplied")
    axes[1].set_yticks([0, 1])
    axes[1].set_yticklabels(["NO", "YES"])
    axes[1].set_xlabel("Time (seconds)")
    axes[1].set_title("Data Center Power Availability")
    axes[1].grid(True)

    fig.suptitle(
        f"Data Center Reliability: {results['scenario']}",
        fontsize=14, fontweight="bold"
    )

    plt.tight_layout()
    plt.show()


def print_results(results):
    downtime, availability = calculate_reliability(results)

    print(f"\n{'=' * 50}")
    print(f"SCENARIO: {results['scenario']}")
    print(f"{'=' * 50}")

    print("\nEVENT LOG")
    print("-" * 50)

    for time, event in results["events"]:
        print(f"{time:8.1f} s | {event}")

    print("\nRELIABILITY METRICS")
    print("-" * 50)
    print(f"Total simulated time: {TOTAL_TIME:.1f} seconds")
    print(f"Critical-load downtime: {downtime:.1f} seconds")
    print(f"Critical-load availability: {availability:.2f}%")


def main():
    print("DATA CENTER BACKUP POWER SIMULATOR")
    print("PHASE 5: RELIABILITY AND EVENT MONITORING")

    print(f"\nIT Load: {IT_LOAD_MW:.1f} MW")
    print(f"UPS Capacity: {UPS_CAPACITY_MWH:.1f} MWh")
    print(f"UPS Efficiency: {UPS_EFFICIENCY * 100:.0f}%")

    runtime_minutes = (
        UPS_CAPACITY_MWH * UPS_EFFICIENCY
        / IT_LOAD_MW * 60
    )

    print(f"Estimated UPS Runtime: {runtime_minutes:.1f} minutes")

    for scenario_name, generator_delay in SCENARIOS.items():
        results = simulate_backup(scenario_name, generator_delay)
        print_results(results)
        plot_results(results)


if __name__ == "__main__":
    main()
