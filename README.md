
# Data Center Power Operations Simulator

An interactive Python-based engineering simulation for
analyzing data center electrical power reliability,
backup generation, and economic dispatch.

## Project Overview

This project models the operation of a simplified data
center electrical power system under normal conditions,
utility disturbances, and backup-power scenarios.

The application combines two engineering capabilities:

1. Power Quality & Backup Reliability
2. Economic Dispatch & Energy Cost Optimization

Both are accessible through a multipage Streamlit dashboard.

## Technologies

- Python
- Streamlit
- Matplotlib
- Python unittest

## Features

### 1. Power Quality Monitoring

- Simulates 60 Hz AC voltage signals
- Calculates RMS voltage
- Detects voltage sags and utility outages
- Displays electrical waveforms
- Records simulated electrical events

### 2. Backup Power Reliability

- Models utility-to-UPS transitions
- Simulates backup generator startup
- Calculates UPS battery discharge
- Checks UPS and generator power ratings
- Detects battery depletion
- Calculates critical-load downtime
- Estimates availability over the simulated period

### 3. Economic Dispatch

- Models hourly electrical demand
- Optimizes grid and on-site generator output
- Applies generator and grid capacity constraints
- Uses quadratic generator operating costs
- Compares optimized costs with grid-only costs
- Calculates modeled electricity cost savings

## Engineering Equations

### RMS Voltage

V_RMS = sqrt(sum(V_i^2) / N)

### UPS Runtime

Runtime (hours) =
Battery Capacity (MWh) × Efficiency / Load (MW)

### Economic Dispatch

Minimize:

C_total = aP_gen^2 + bP_gen + price × P_grid

Subject to:

P_grid + P_gen = P_demand

0 <= P_grid <= Grid Capacity

0 <= P_gen <= Generator Capacity

For an unconstrained generator operating point:

2aP_gen + b = Grid Electricity Price

## Example Economic Dispatch Results

Under illustrative prices and generator costs:

| Metric | Result |
|---|---:|
| Grid-only daily cost | $12,520.00 |
| Optimized daily cost | $10,348.75 |
| Modeled savings | $2,171.25 |
| Modeled cost reduction | 17.34% |

These results are based on synthetic inputs and
simplified operating assumptions.

## Running the Application

Install dependencies:

pip install streamlit matplotlib

Run the application:

python -m streamlit run dashboard.py

Open the local address provided by Streamlit.

The application includes two pages:

- Power Reliability
- Economic Dispatch

## Engineering Validation

The project includes automated tests for:

- Electrical power balance
- Generation capacity constraints
- Economic dispatch calculations
- RMS voltage calculations
- Generator startup and failure scenarios
- UPS battery behavior
- Critical-load availability

Tests can be run using:

python -m unittest discover -p "test_*.py"

## Model Limitations

This is an educational engineering simulation.

- Electrical waveforms are currently synthetic.
- No live Red Pitaya measurements are integrated.
- Backup transfers are idealized.
- Economic dispatch excludes generator startup costs,
  ramp limits, transmission losses, and emissions rules.
- On-site generation is assumed to be permitted for
  economic operation.
- Reported availability applies only to simulated
  scenarios, not real-world data center uptime.

The project is not intended to control real electrical
infrastructure or replace protection engineering studies.

## Future Development

- Integrate low-voltage Red Pitaya measurements
- Add more realistic generator operating constraints
- Incorporate electrical demand forecasting
- Expand reliability and contingency analysis
- Improve the dashboard and engineering reports


## Dashboard Screenshots

### Power Reliability Dashboard

Simulates voltage disturbances, UPS battery
discharge, and automatic backup generator operation.

![Power Reliability Dashboard](screenshots/power_reliability.png)

### Economic Dispatch Dashboard

Optimizes grid purchases and on-site generation
to minimize modeled electricity operating costs.

![Economic Dispatch Dashboard](screenshots/economic_dispatch.png)
