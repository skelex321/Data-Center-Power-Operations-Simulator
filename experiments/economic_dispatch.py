
import matplotlib.pyplot as plt

# ==========================================
# DATA CENTER ECONOMIC DISPATCH OPTIMIZER
# Phase 8: Power Operations Integration
# ==========================================

# System parameters
GRID_CAPACITY_MW = 10.0
GENERATOR_CAPACITY_MW = 6.0

# Generator cost function ($/hour):
# C(P) = aP^2 + bP
A = 5.0
B = 65.0

# Illustrative hourly data
HOURS = list(range(24))

DEMAND_MW = [
    4, 4, 4, 4, 4, 5,
    5, 6, 6, 6, 6, 6,
    7, 7, 7, 7, 7, 7,
    6, 6, 5, 5, 4, 4
]

GRID_PRICE = [
    45, 42, 40, 40, 43, 50,
    60, 75, 90, 110, 125, 130,
    140, 145, 150, 140, 135, 120,
    100, 85, 70, 60, 50, 45
]


def generator_cost(power):
    return A * power ** 2 + B * power


def optimize_dispatch(demand, grid_price):
    # Generator output must satisfy:
    # 0 <= Pg <= generator capacity
    # 0 <= Pgrid <= grid capacity
    minimum_generation = max(
        0.0, demand - GRID_CAPACITY_MW
    )

    maximum_generation = min(
        demand, GENERATOR_CAPACITY_MW
    )

    if minimum_generation > maximum_generation:
        raise ValueError(
            "Demand exceeds available capacity."
        )

    # Economic dispatch:
    # dC/dPg = 2*a*Pg + b = grid price
    optimal_generation = (
        (grid_price - B) / (2 * A)
    )

    # Enforce generator/grid constraints
    generator_power = max(
        minimum_generation,
        min(optimal_generation, maximum_generation)
    )

    grid_power = demand - generator_power

    generator_expense = generator_cost(
        generator_power
    )

    grid_expense = grid_power * grid_price

    total_cost = generator_expense + grid_expense

    return (
        grid_power,
        generator_power,
        total_cost
    )


def main():
    grid_dispatch = []
    generator_dispatch = []
    optimized_costs = []
    grid_only_costs = []

    print("DATA CENTER ECONOMIC DISPATCH")
    print("=" * 65)

    print(
        f"{'Hour':<7}"
        f"{'Demand':<10}"
        f"{'Grid':<10}"
        f"{'Generator':<12}"
        f"{'Cost ($)':<12}"
    )

    for hour, demand, price in zip(
        HOURS, DEMAND_MW, GRID_PRICE
    ):
        grid, generator, cost = optimize_dispatch(
            demand, price
        )

        grid_only_cost = demand * price

        grid_dispatch.append(grid)
        generator_dispatch.append(generator)
        optimized_costs.append(cost)
        grid_only_costs.append(grid_only_cost)

        print(
            f"{hour:<7}"
            f"{demand:<10.1f}"
            f"{grid:<10.2f}"
            f"{generator:<12.2f}"
            f"{cost:<12.2f}"
        )

    optimized_total = sum(optimized_costs)
    grid_only_total = sum(grid_only_costs)
    savings = grid_only_total - optimized_total

    print("\nDAILY OPERATING COSTS")
    print("-" * 40)
    print(f"Grid-only cost: ${grid_only_total:,.2f}")
    print(f"Optimized cost: ${optimized_total:,.2f}")
    print(f"Modeled savings: ${savings:,.2f}")

    print("\nAll hourly periods are one hour long.")
    print("Costs exclude startup, fuel logistics,")
    print("emissions, and maintenance constraints.")

    # Plot results
    fig, axes = plt.subplots(
        3, 1, figsize=(12, 10), sharex=True
    )

    # Electrical dispatch
    axes[0].bar(
        HOURS, grid_dispatch,
        label="Grid Supply"
    )

    axes[0].bar(
        HOURS, generator_dispatch,
        bottom=grid_dispatch,
        label="On-Site Generator"
    )

    axes[0].set_ylabel("Power (MW)")
    axes[0].set_title("Optimized Power Dispatch")
    axes[0].legend()
    axes[0].grid(axis="y", alpha=0.3)

    # Grid electricity price
    axes[1].plot(
        HOURS, GRID_PRICE,
        marker="o",
        label="Grid Price"
    )

    axes[1].set_ylabel("Price ($/MWh)")
    axes[1].set_title("Hourly Electricity Price")
    axes[1].grid(True)

    # Operating cost comparison
    axes[2].plot(
        HOURS, grid_only_costs,
        marker="o",
        label="Grid Only"
    )

    axes[2].plot(
        HOURS, optimized_costs,
        marker="s",
        label="Optimized Dispatch"
    )

    axes[2].set_xlabel("Hour")
    axes[2].set_ylabel("Cost ($/hour)")
    axes[2].set_title("Operating Cost Comparison")
    axes[2].legend()
    axes[2].grid(True)

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
