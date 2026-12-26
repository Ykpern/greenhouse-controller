import argparse
import json
import random

class Controller:

    def __init__(self):
        self.fan = False
        self.pump = False

    def update(self, temp, soil):
        if temp >= 29:
            self.fan = True
        elif temp <= 26:
            self.fan = False
        if soil <= 30:
            self.pump = True
        elif soil >= 55:
            self.pump = False
        return {'fan': self.fan, 'pump': self.pump}

def simulate(steps, seed=3):
    rng = random.Random(seed)
    c = Controller()
    temp = 27
    soil = 50
    for i in range(steps):
        action = c.update(temp, soil)
        yield {'step': i, 'temperature_c': round(temp, 1), 'soil_percent': round(soil, 1), **action}
        temp += rng.uniform(0.2, 1.5) - (2.5 if action['fan'] else 0)
        soil = max(0, min(100, soil + rng.uniform(-4, -1) + (10 if action['pump'] else 0)))
if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--steps', type=int, default=12)
    a = p.parse_args()
    for row in simulate(a.steps):
        print(json.dumps(row))
