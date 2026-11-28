# core/state_machine.py
class State:
    def __init__(self, name):
        self.name = name
        self.duration = 0.0
    def on_enter(self, pet): self.duration = 0.0
    def on_exit(self, pet): pass
    def update(self, pet, dt): self.duration += dt

class StateMachine:
    def __init__(self):
        self.states = {}
        self.current = None
    def add_state(self, state): self.states[state.name] = state
    def set_initial(self, name):
        self.current = self.states[name]
        self.current.on_enter(None)
    def change(self, name, pet=None):
        if name in self.states:
            if self.current: self.current.on_exit(pet)
            self.current = self.states[name]
            self.current.on_enter(pet)
    def update(self, pet, dt):
        if self.current: self.current.update(pet, dt)