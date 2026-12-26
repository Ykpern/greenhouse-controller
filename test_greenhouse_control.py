from greenhouse_control import Controller, simulate
c = Controller()
assert c.update(30, 20) == {'fan': True, 'pump': True}
assert c.update(27, 40) == {'fan': True, 'pump': True}
assert c.update(25, 60) == {'fan': False, 'pump': False}
assert len(list(simulate(10))) == 10
print('4 checks passed')
