
import math
import matplotlib.pyplot as plt

# ==========================================
# DATA CENTER POWER QUALITY MONITOR
# Phase 3: Continuous Disturbance Detection
# ==========================================

# Simulation settings
SAMPLE_RATE = 6000
FREQUENCY = 60
DURATION = 2.0

# Moving RMS window: one 60 Hz cycle
WINDOW_SIZE = 100


# Generate a continuous AC signal
def generate_signal():
    times = []
    voltages = []

    for n in range(int(SAMPLE_RATE * DURATION)):
        time = n / SAMPLE_RATE

        # Simulated utility voltage conditions
        if time < 0.5:
            voltage_pu = 1.0
        elif time < 0.9:
            voltage_pu = 0.7
        elif time < 1.5:
            voltage_pu = 1.0
        elif time < 1.8:
            voltage_pu = 0.0
        else:
            voltage_pu = 1.0

        voltage = (
            math.sqrt(2)
            * voltage_pu
            * math.sin(2 * math.pi * FREQUENCY * time)
        )

        times.append(time)
        voltages.append(voltage)

    return times, voltages


# Calculate moving RMS voltage
def calculate_moving_rms(voltages):
    rms_values = []
    sum_squares = 0.0

    for i, voltage in enumerate(voltages):
        sum_squares += voltage ** 2

        if i >= WINDOW_SIZE:
            sum_squares -= voltages[i - WINDOW_SIZE] ** 2

        count = min(i + 1, WINDOW_SIZE)

        rms = math.sqrt(max(sum_squares, 0.0) / count)
        rms_values.append(rms)

    return rms_values


# Classify power conditions
def classify_voltage(rms):
    if rms < 0.1:
        return "POWER OUTAGE"
    elif rms < 0.9:
        return "VOLTAGE SAG"
    else:
        return "NORMAL"


# Detect transitions between conditions
def detect_events(times, rms_values):
    events = []
    previous_status = None

    # Wait until the first full RMS window
    for i in range(WINDOW_SIZE - 1, len(rms_values)):
        status = classify_voltage(rms_values[i])

        if status != previous_status:
            events.append((times[i], status))
            previous_status = status

    return events


# Plot voltage and RMS
def plot_results(times, voltages, rms_values, events):
    fig, axes = plt.subplots(2, 1, figsize=(12, 8),
                             sharex=True)

    axes[0].plot(times, voltages,
                 color="royalblue", linewidth=0.8)
    axes[0].set_title("Simulated Utility Voltage")
    axes[0].set_ylabel("Instantaneous Voltage (pu)")
    axes[0].grid(True)

    axes[1].plot(times, rms_values,
                 color="darkgreen", linewidth=2,
                 label="Moving RMS")

    # Voltage sag and outage thresholds
    axes[1].axhline(0.9, color="orange",
                    linestyle="--",
                    label="Sag threshold (0.9 pu)")

    axes[1].axhline(0.1, color="red",
                    linestyle="--",
                    label="Outage threshold (0.1 pu)")

    # Mark detected transitions
    for event_time, status in events:
        axes[1].axvline(event_time, color="gray",
                        linestyle=":", alpha=0.6)

    axes[1].set_title("Moving RMS Voltage and Event Detection")
    axes[1].set_xlabel("Time (seconds)")
    axes[1].set_ylabel("RMS Voltage (pu)")
    axes[1].legend()
    axes[1].grid(True)

    plt.suptitle(
        "Data Center Power Quality Monitoring - Phase 3",
        fontsize=14,
        fontweight="bold"
    )

    plt.tight_layout()
    plt.show()


def main():
    times, voltages = generate_signal()

    rms_values = calculate_moving_rms(voltages)
    events = detect_events(times, rms_values)

    print("DATA CENTER POWER QUALITY MONITOR")
    print("---------------------------------")
    print("EVENT DETECTION LOG\n")

    for event_time, status in events:
        print(f"Time: {event_time:.3f} s | {status}")

    plot_results(times, voltages, rms_values, events)


if __name__ == "__main__":
    main()
