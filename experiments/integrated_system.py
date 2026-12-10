
import math
import matplotlib.pyplot as plt

# ==========================================
# DATA CENTER POWER MANAGEMENT SYSTEM
# Phase 6: Integrated Monitoring and Backup
# ==========================================

# Electrical signal settings
SAMPLE_RATE = 6000
FREQUENCY = 60
TIME_STEP = 0.1
TOTAL_TIME = 12.0

# Data center settings
IT_LOAD_MW = 5.0
UPS_CAPACITY_MWH = 0.01
UPS_EFFICIENCY = 0.95
GENERATOR_START_DELAY = 2.0

# Note: Small UPS capacity and fast startup are used
# to demonstrate transitions in a short simulation.


def utility_voltage(time):
    """Return simulated utility voltage in per unit."""

    if time < 2.0:
        return 1.0

    if time < 2.7:
        return 0.7  # Voltage sag

    if time < 3.0:
        return 1.0  # Recovery

    if time < 10.0:
        return 0.0  # Utility outage

    return 1.0  # Power restored


def calculate_rms(samples):
    """Calculate RMS voltage from a set of samples."""

    return math.sqrt(
        sum(v * v for v in samples) / len(samples)
    )


def classify_voltage(rms):
    """Classify measured utility voltage."""

    if rms < 0.1:
        return "OUTAGE"

    if rms < 0.9:
        return "VOLTAGE SAG"

    return "NORMAL"


def simulate_system(generator_available=True):
    times = []
    voltages = []
    rms_values = []
    battery_levels = []
    power_sources = []
    load_supplied = []
    events = []

    battery_energy = UPS_CAPACITY_MWH

    previous_condition = None
    previous_source = None
    outage_detected_at = None

    low_battery_alarm = False
    critical_battery_alarm = False

    samples_per_step = int(SAMPLE_RATE * TIME_STEP)
    samples_per_cycle = int(SAMPLE_RATE / FREQUENCY)

    total_steps = int(TOTAL_TIME / TIME_STEP)

    downtime = 0.0

    for step in range(total_steps):

        time = step * TIME_STEP
        block = []

        # Generate one block of AC voltage samples
        for n in range(samples_per_step):
            sample_time = (
                step * samples_per_step + n
            ) / SAMPLE_RATE

            amplitude = utility_voltage(sample_time)

            voltage = (
                math.sqrt(2)
                * amplitude
                * math.sin(
                    2 * math.pi * FREQUENCY * sample_time
                )
            )

            block.append(voltage)

            times.append(sample_time)
            voltages.append(voltage)

        # Measure RMS over the final 60 Hz cycle
        rms = calculate_rms(block[-samples_per_cycle:])
        condition = classify_voltage(rms)

        # Log voltage condition changes
        if condition != previous_condition:
            events.append(
                (time + TIME_STEP, f"Utility: {condition}")
            )
            previous_condition = condition

        # Detect the beginning of an outage
        if condition == "OUTAGE":
            if outage_detected_at is None:
                outage_detected_at = time + TIME_STEP
        else:
            outage_detected_at = None

        # Check whether generator is ready
        generator_ready = (
            generator_available
            and outage_detected_at is not None
            and time + TIME_STEP >=
            outage_detected_at + GENERATOR_START_DELAY
        )

        # Determine which source supplies the load
        if condition != "OUTAGE":
            source = "UTILITY"
            supplied = True

        elif generator_ready:
            source = "GENERATOR"
            supplied = True

        else:
            energy_required = (
                IT_LOAD_MW * TIME_STEP
                / (3600.0 * UPS_EFFICIENCY)
            )

            if battery_energy >= energy_required:
                source = "UPS"
                supplied = True
                battery_energy -= energy_required

            else:
                source = "NO POWER"
                supplied = False
                battery_energy = 0.0

        # Log power source transitions
        if source != previous_source:
            events.append(
                (time + TIME_STEP, f"Power source: {source}")
            )
            previous_source = source

        # Calculate battery charge
        battery_percent = (
            battery_energy / UPS_CAPACITY_MWH * 100
        )

        if battery_percent <= 20 and not low_battery_alarm:
            events.append(
                (time + TIME_STEP, "WARNING: Battery <= 20%")
            )
            low_battery_alarm = True

        if battery_percent <= 10 and not critical_battery_alarm:
            events.append(
                (time + TIME_STEP, "CRITICAL: Battery <= 10%")
            )
            critical_battery_alarm = True

        if not supplied:
            downtime += TIME_STEP

        rms_values.append(rms)
        battery_levels.append(battery_percent)
        power_sources.append(source)
        load_supplied.append(int(supplied))

    availability = (
        (TOTAL_TIME - downtime) / TOTAL_TIME * 100
    )

    return {
        "times": times,
        "voltages": voltages,
        "rms": rms_values,
        "battery": battery_levels,
        "sources": power_sources,
        "load": load_supplied,
        "events": events,
        "downtime": downtime,
        "availability": availability
    }


def plot_results(results, scenario_name):

    fig, axes = plt.subplots(
        3, 1, figsize=(12, 9), sharex=True
    )

    times = results["times"]

    # Graph 1: Utility voltage waveform
    axes[0].plot(
        times[::8],
        results["voltages"][::8],
        color="royalblue",
        linewidth=0.7
    )

    axes[0].set_title("Utility Voltage")
    axes[0].set_ylabel("Voltage (pu)")
    axes[0].grid(True)

    # Graph 2: RMS voltage
    step_times = [
        (i + 1) * TIME_STEP
        for i in range(len(results["rms"]))
    ]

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
    axes[1].set_ylabel("RMS Voltage (pu)")
    axes[1].legend()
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

    axes[2].set_title("UPS Battery Charge")
    axes[2].set_ylabel("Charge (%)")
    axes[2].set_xlabel("Time (seconds)")
    axes[2].legend()
    axes[2].grid(True)

    fig.suptitle(
        f"Data Center Power Management - {scenario_name}",
        fontsize=14,
        fontweight="bold"
    )

    plt.tight_layout()
    plt.show()


def print_results(results, scenario_name):

    print("\n" + "=" * 55)
    print(f"SCENARIO: {scenario_name}")
    print("=" * 55)

    print("\nEVENT LOG")
    print("-" * 55)

    for time, event in results["events"]:
        print(f"{time:7.2f} s | {event}")

    print("\nRELIABILITY METRICS")
    print("-" * 55)

    print(
        f"Critical-load downtime: "
        f"{results['downtime']:.2f} seconds"
    )

    print(
        f"Critical-load availability: "
        f"{results['availability']:.2f}%"
    )


def main():

    print("DATA CENTER POWER MANAGEMENT SYSTEM")
    print("PHASE 6: INTEGRATED SIMULATION")
    print("-----------------------------------")

    print(f"IT Load: {IT_LOAD_MW:.1f} MW")
    print(f"UPS Capacity: {UPS_CAPACITY_MWH:.3f} MWh")

    scenarios = {
        "Generator Available": True,
        "Generator Failure": False
    }

    for scenario_name, generator_available in scenarios.items():

        results = simulate_system(generator_available)

        print_results(results, scenario_name)
        plot_results(results, scenario_name)


if __name__ == "__main__":
    main()
