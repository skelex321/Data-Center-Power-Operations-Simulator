
# ==========================================
# DATA CENTER ECONOMIC DISPATCH ENGINE
# Shared engineering calculation module
# ==========================================

HOURS = list(range(24))

DEMAND_MW = [
    4, 4, 4, 4, 4, 5,
    5, 6, 6, 6, 6, 6,
    7, 7, 7, 7, 7, 7,
    6, 6, 5, 5, 4, 4
]

GRID_PRICES = [
    45, 42, 40, 40, 43, 50,
    60, 75, 90, 110, 125, 130,
    140, 145, 150, 140, 135, 120,
    100, 85, 70, 60, 50, 45
]

HOURS_PER_PERIOD = 1.0


def generator_cost(power, a, b):
    """Calculate generator operating cost ($/hour)."""
    return a * power ** 2 + b * power


def optimize_dispatch(
    demand,
    price,
    generator_capacity,
    grid_capacity,
    a,
    b,
    generator_enabled=True
):
    """Minimize operating cost for one hour."""

    minimum_generation = max(
        0.0, demand - grid_capacity
    )

    maximum_generation = min(
        demand, generator_capacity
    )

    if not generator_enabled:
        maximum_generation = 0.0

    if minimum_generation > maximum_generation:
        return None

    # Incremental cost:
    # dC/dP = 2aP + b
    if a > 0:
        optimal_generation = (price - b) / (2 * a)
    else:
        optimal_generation = (
            maximum_generation
            if price > b
            else minimum_generation
        )

    generator_power = max(
        minimum_generation,
        min(optimal_generation, maximum_generation)
    )

    grid_power = demand - generator_power

    total_cost = (
        generator_cost(generator_power, a, b)
        + grid_power * price
    ) * HOURS_PER_PERIOD

    return grid_power, generator_power, total_cost


def simulate_dispatch(
    demand_scale=1.0,
    generator_capacity=6.0,
    grid_capacity=10.0,
    a=5.0,
    b=65.0,
    generator_enabled=True
):
    """Calculate the complete 24-hour dispatch schedule."""

    results = {
        "hours": [],
        "demand": [],
        "grid": [],
        "generator": [],
        "optimized_cost": [],
        "grid_only_cost": [],
        "prices": []
    }

    for hour, base_demand, price in zip(
        HOURS, DEMAND_MW, GRID_PRICES
    ):
        demand = base_demand * demand_scale

        solution = optimize_dispatch(
            demand,
            price,
            generator_capacity,
            grid_capacity,
            a,
            b,
            generator_enabled
        )

        if solution is None:
            return None

        grid, generator, cost = solution

        results["hours"].append(hour)
        results["demand"].append(demand)
        results["grid"].append(grid)
        results["generator"].append(generator)
        results["optimized_cost"].append(cost)

        results["grid_only_cost"].append(
            demand * price * HOURS_PER_PERIOD
        )

        results["prices"].append(price)

    return results


def validate_dispatch(results, grid_capacity,
                      generator_capacity):
    """Check power balance and capacity constraints."""

    if results is None:
        return False

    for demand, grid, generator in zip(
        results["demand"],
        results["grid"],
        results["generator"]
    ):
        if abs(grid + generator - demand) > 1e-8:
            return False

        if not (0 <= grid <= grid_capacity + 1e-8):
            return False

        if not (
            0 <= generator <= generator_capacity + 1e-8
        ):
            return False

    return True
