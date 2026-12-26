# Greenhouse Controller Simulator

[![Tests](https://github.com/Ykpern/greenhouse-controller/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/greenhouse-controller/actions/workflows/tests.yml)

A basic closed-loop controller needs stable decisions when sensor readings cross thresholds. This greenhouse model demonstrates fan and pump states under synthetic temperature and soil readings.

## How it works

The controller updates virtual actuators using high/low thresholds. The replay reports duty and transitions. The independent actuator model preserves state until the opposite threshold is crossed and counts switches, exposing how hysteresis avoids unnecessary toggling.

### Fan and pump hysteresis

The independent actuator guard retains an existing state while a reading stays between its on and off thresholds.

```mermaid
flowchart TD
    A["Temperature and soil reading"] --> B["Select fan or pump guard"]
    B --> C["Use fan 28/25 or pump 25/45 thresholds"]
    C --> D{"Actuator currently active?"}
    D -->|Yes| E{"Clear threshold crossed?"}
    E -->|Yes| F["Switch off"]
    E -->|No| G["Keep active"]
    D -->|No| H{"Activation threshold crossed?"}
    H -->|Yes| I["Switch on"]
    H -->|No| J["Keep inactive"]
    F --> K["Record switch and resulting state"]
    I --> K
    G --> L["Record resulting state"]
    J --> L
    K --> M{"More guards or samples?"}
    L --> M
    M -->|Yes| B
    M -->|No| N["Fan/pump switch counts and pump-on steps"]
```

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/greenhouse-controller.git
cd greenhouse-controller
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

### Standalone domain tool

Run the standalone synthetic greenhouse model for twelve time steps.

```sh
python greenhouse_control.py --steps 12
```

## Input and sample results

`samples` supplies temperature and soil values for each simulated step.

| Field | Shape in the fixture |
| --- | --- |
| `samples` | array (3 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "samples": [
    {
      "temperature": 30,
      "soil": 20
    },
    {
      "temperature": 27,
      "soil": 40
    },
    {
      "temperature": 25,
      "soil": 60
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `fan_duty` | Main fan duty fraction | `0.6666666666666666` |
| `engineering_analysis.fan_switches` | Fan state changes | `2` |
| `engineering_analysis.pump_on_steps` | Steps with pump active | `2` |

The `engineering_analysis` section comes from `actuator_hysteresis.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Move readings around activation and clearance thresholds and compare the number of switch events.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`greenhouse_control.py`](greenhouse_control.py) | Replay fan and pump control. |
| [`greenhouse_simulation.py`](greenhouse_simulation.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`actuator_hysteresis.py`](actuator_hysteresis.py) | Count hysteretic transitions. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

Core checks: Activation, hysteresis retention, deactivation and simulation length.

The scenario and `actuator_hysteresis.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_actuator_hysteresis.py`](test_actuator_hysteresis.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['fan_switches'], 2)
self.assertEqual(report['pump_on_steps'], 2)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_greenhouse_control.py
python test_greenhouse_simulation.py
python test_server.py
python test_actuator_hysteresis.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

No physical controller, plant-specific calibration, sensor faults or electrical safety logic is provided.

A natural next step would be to integrate calibrated sensor drivers, watchdogs and physical safety interlocks for a real controller.
