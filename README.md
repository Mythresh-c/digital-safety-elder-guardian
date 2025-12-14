# Digital Elder Safety Guardian

A multi-agent intelligent system for elderly care monitoring, featuring a Streamlit dashboard with statistical anomaly detection.

## Project Structure

- `app.py`: Main Streamlit application entry point.
- `agents/`: Contains the intelligent agents (Observer, Profiler, Guardian, Liaison).
- `utils/`: Utility scripts for data generation and type definitions.
- `activity_data.json`: Synthetic activity data used for simulation.

## Setup & Running

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the application:
   ```bash
   streamlit run app.py
   ```

## Agents

- **Observer**: Parses raw activity logs.
- **Profiler**: Builds statistical baselines from historical data.
- **Guardian**: Detects anomalies using Z-scores and rule-based logic.
- **Liaison**: Generates human-centric messages for caregivers.
