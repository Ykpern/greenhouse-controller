"""Replay sensor samples through the hysteresis controller, record fan and pump transitions, and calculate duty-cycle and environmental excursions."""
from app import Controller

def run(data):
    controller = Controller()
    trace = []
    changes = []
    for i, s in enumerate(data['samples']):
        old = {'fan': controller.fan, 'pump': controller.pump}
        out = controller.update(s['temperature'], s['soil'])
        trace.append({'step': i, **s, **out})
        for device in out:
            if old[device] != out[device]:
                changes.append({'step': i, 'device': device, 'enabled': out[device]})
    return {'trace': trace, 'transitions': changes, 'fan_duty': sum((t['fan'] for t in trace)) / max(1, len(trace)), 'pump_duty': sum((t['pump'] for t in trace)) / max(1, len(trace))}
