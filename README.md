# Greenhouse Controller Simulator

A basic closed-loop controller needs stable decisions when sensor readings cross thresholds. This greenhouse model demonstrates fan and pump states under synthetic temperature and soil readings.

[![Tests](https://github.com/Ykpern/greenhouse-controller/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/greenhouse-controller/actions/workflows/tests.yml)

## Hysteresis creates state between thresholds

The controller updates virtual actuators using high/low thresholds. The replay reports duty and transitions. The independent actuator model preserves state until the opposite threshold is crossed and counts switches, exposing how hysteresis avoids unnecessary toggling.

An actuator does not need to switch merely because a value falls between its on and off boundaries. Counting transitions shows how state memory affects switching compared with a single threshold.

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

### Source paths

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`greenhouse_control.py`](greenhouse_control.py) | Replay fan and pump control | `Controller`, `simulate` |
| [`greenhouse_simulation.py`](greenhouse_simulation.py) | Actuator duty report (scenario orchestration) | `base_run`, `run` |
| [`actuator_hysteresis.py`](actuator_hysteresis.py) | Count hysteretic transitions | `Actuator`, `analyze` |

## Three temperatures, persistent actuator state

The synthetic temperature and soil values move from hot and dry to cooler and wetter. The model reports fan duty of two thirds, two fan switches and two pump-on steps in its replay.

`samples` supplies temperature and soil values for each simulated step.

Input from [`examples/scenario.json`](examples/scenario.json):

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

| Measurement | Result | Report field |
| --- | --- | --- |
| Main fan duty fraction | `0.6666666666666666` | `fan_duty` |
| Fan state changes | `2` | `engineering_analysis.fan_switches` |
| Steps with pump active | `2` | `engineering_analysis.pump_on_steps` |

## Reproduce the simulation

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/greenhouse-controller.git
cd greenhouse-controller
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

### Direct domain commands

Run the standalone synthetic greenhouse model for twelve time steps.

```sh
python greenhouse_control.py --steps 12
```

## Explore a different input

Move readings around activation and clearance thresholds and compare the number of switch events.

## Model assumptions and limits

No physical controller, plant-specific calibration, sensor faults or electrical safety logic is provided.

Further work: Integrate calibrated sensor drivers, watchdogs and physical safety interlocks for a real controller.

## Algorithm verification

Core checks: Activation, hysteresis retention, deactivation and simulation length.

[`test_actuator_hysteresis.py`](test_actuator_hysteresis.py) checks the sample invariants, including:

```python
self.assertEqual(report['fan_switches'], 2)
self.assertEqual(report['pump_on_steps'], 2)
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_greenhouse_control.py
python test_greenhouse_simulation.py
python test_server.py
python test_actuator_hysteresis.py
python test_client.py
python test_batch_runner.py
```

<details>
<summary>Interactive replay — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
