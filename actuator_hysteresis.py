"""Independent actuator hysteresis and switch-count accounting."""

class Actuator:
    def __init__(self,enable,disable):
        self.enable,self.disable=enable,disable
        self.active=False; self.switches=0
    def update(self,value):
        before=self.active
        if not self.active and self.enable(value): self.active=True
        elif self.active and self.disable(value): self.active=False
        self.switches+=before!=self.active
        return self.active

def analyze(data):
    fan=Actuator(lambda v:v>=28,lambda v:v<=25)
    pump=Actuator(lambda v:v<=25,lambda v:v>=45)
    rows=[]
    for reading in data["samples"]:
        rows.append({"fan":fan.update(reading["temperature"]),"pump":pump.update(reading["soil"])})
    return {"timeline":rows,"fan_switches":fan.switches,"pump_switches":pump.switches,
            "pump_on_steps":sum(r["pump"] for r in rows)}
