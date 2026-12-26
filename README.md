# Greenhouse Controller Simulator

Simulate a greenhouse thermostat, humidity and soil moisture controller. Uses hysteresis for fans and pumps to reduce rapid switching. No physical actuator control.

## Run

```sh
python app.py --steps 12
```

## Test

```sh
python test_app.py
```

This educational prototype uses Python 3.10+ and the standard library.

## Design and implementation

**Domain:** IoT hysteresis control

A controller switches simulated fan and pump states at high/low thresholds; a model advances temperature and soil values.

## Data contract and behavior

Each step reports temperature, soil percentage, fan and pump booleans. Simulation uses a fixed random seed.

## Repository structure

| File | Responsibility |
|---|---|
| app.py | Core implementation and application entry point |
| README.md | Usage and project documentation |
| test_app.py | Automated functional checks |
| .github/workflows/tests.yml | GitHub Actions workflow |

## Test coverage

Activation, hysteresis retention, deactivation and simulation length.

The test suite runs locally without third-party dependencies or production credentials. Continuous integration executes the same project-level test command.

## Engineering trade-offs and next steps

This repository is a self-contained implementation prototype. For a larger or production deployment: Integrate calibrated sensor drivers, watchdogs and physical safety interlocks for a real controller.
