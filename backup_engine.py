
import math

# ============================================
# DATA CENTER BACKUP POWER ENGINE
# Phase 12: Shared Reliability Simulation
# ============================================

SAMPLE_RATE = 6000
FREQUENCY = 60.0
TIME_STEP = 0.05
UPS_EFFICIENCY = 0.95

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
    """Return simulated RMS voltage in per unit."""

    if SAG_START <= time < SAG_END:
        return 0.7

    if OUTAGE_START <= time < OUTAGE_START + outage_duration:
        return 0.0

    return 1.0


def calculate_rms(samples):
    """Calculate root mean square voltage."""

    if not samples:
        raise ValueError("Cannot calculate RMS of empty samples")

    return math.sqrt(
        sum(value ** 2 for value in samples) / len(samples)
    )


def classify_voltage(rms):
    """Classify voltage using demonstration thresholds."""

    if rms < 0.1:
        return "OUTAGE"

    if rms < 0.9:
        return "VOLTAGE SAG"

    return "NORMAL"


def simulate_system(
    it_load_mw=5.0,
    ups_capacity_kwh=10.0,
    ups_power_mw=6.0,
    generator_delay=2.0,
    generator_capacity_mw=6.0,
    generator_available=True,
    outage_duration=7.0
):
    """Simulate utility monitoring and backup operation."""

    if it_load_mw <= 0:
        raise ValueError("IT load must be positive")

    if ups_capacity_kwh <= 0:
        raise ValueError("UPS capacity must be positive")

    if ups_power_mw < 0 or generator_capacity_mw < 0:
        raise ValueError("Power ratings cannot be negative")

    if generator_delay < 0 or outage_duration <= 0:
        raise ValueError("Invalid delay or outage duration")

    total_time = max(
        15.0,
        OUTAGE_START + outage_duration + 2.0
    )

    steps = round(total_time / TIME_STEP)
    samples_per_step = round(SAMPLE_RATE * TIME_STEP)
    samples_per_cycle = round(SAMPLE_RATE / FREQUENCY)

    battery_capacity = ups_capacity_kwh / 1000.0
    battery_energy = battery_capacity

    times = []
    waveform = []
    step_times = []
    rms_values = []
    battery_levels = []
    sources = []
    load_supplied = []
    supplied_fractions = []
    events = []

    previous_condition = None
    previous_source = None
    outage_detected_at = None

    warning_triggered = False
    critical_triggered = False

    downtime = 0.0

    for step in range(steps):
        start_time = step * TIME_STEP
        end_time = (step + 1) * TIME_STEP

        block = []

        # Generate simulated 60 Hz voltage samples
        for n in range(samples_per_step):
            sample_time = (
                step * samples_per_step + n
            ) / SAMPLE_RATE

            amplitude = utility_voltage(
                sample_time, outage_duration
            )

            voltage = (
                math.sqrt(2.0)
                * amplitude
                * math.sin(
                    2.0 * math.pi * FREQUENCY * sample_time
                )
            )

            block.append(voltage)
            times.append(sample_time)
            waveform.append(voltage)

        # RMS measurement over the last full AC cycle
        rms = calculate_rms(
            block[-samples_per_cycle:]
        )

        condition = classify_voltage(rms)

        if condition != previous_condition:
            events.append(
                (end_time, f"Utility: {condition}")
            )
            previous_condition = condition

        # Detect outage and begin generator startup timer
        if condition == "OUTAGE":
            if outage_detected_at is None:
                outage_detected_at = end_time
        else:
            outage_detected_at = None

        generator_ready = (
            generator_available
            and outage_detected_at is not None
            and end_time >= (
                outage_detected_at + generator_delay
            )
            and generator_capacity_mw >= it_load_mw
        )

        # Battery energy needed for a full time step
        energy_required = (
            it_load_mw * TIME_STEP
            / (3600.0 * UPS_EFFICIENCY)
        )

        supplied_fraction = 1.0

        # Choose source and account for battery discharge
        if condition != "OUTAGE":
            source = "UTILITY"

        elif generator_ready:
            source = "GENERATOR"

        elif ups_power_mw >= it_load_mw and battery_energy > 0:
            energy_delivered = min(
                battery_energy, energy_required
            )

            battery_energy -= energy_delivered

            supplied_fraction = (
                energy_delivered / energy_required
            )

            if supplied_fraction >= 1.0 - 1e-10:
                source = "UPS"
            else:
                source = "NO POWER"

        else:
            source = "NO POWER"
            supplied_fraction = 0.0

        battery_energy = max(0.0, battery_energy)

        downtime += TIME_STEP * (1.0 - supplied_fraction)

        if source != previous_source:
            events.append(
                (end_time, f"Power source: {source}")
            )
            previous_source = source

        battery_percent = (
            battery_energy / battery_capacity * 100.0
        )

        if battery_percent <= 20 and not warning_triggered:
            events.append(
                (end_time, "WARNING: UPS battery <= 20%")
            )
            warning_triggered = True

        if battery_percent <= 10 and not critical_triggered:
            events.append(
                (end_time, "CRITICAL: UPS battery <= 10%")
            )
            critical_triggered = True

        step_times.append(end_time)
        rms_values.append(rms)
        battery_levels.append(battery_percent)
        sources.append(SOURCE_CODES[source])

        # 1 if powered at the end of the interval
        load_supplied.append(
            int(supplied_fraction >= 1.0 - 1e-10)
        )
        supplied_fractions.append(supplied_fraction)

    availability = (
        (total_time - downtime) / total_time * 100.0
    )

    theoretical_runtime = (
        battery_capacity * UPS_EFFICIENCY
        / it_load_mw * 3600.0
    )

    return {
        "times": times,
        "waveform": waveform,
        "step_times": step_times,
        "rms": rms_values,
        "battery": battery_levels,
        "sources": sources,
        "load": load_supplied,
        "supplied_fractions": supplied_fractions,
        "events": events,
        "downtime": downtime,
        "availability": availability,
        "runtime": theoretical_runtime
    }
