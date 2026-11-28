# core/animation.py
class AnimationPlayer:
    def __init__(self, frames, fps=8, loop=True):
        self.frames = frames
        self.fps = fps
        self.loop = loop
        self._timer = 0.0
        self._index = 0

    def update(self, dt):
        if self.fps <= 0: return
        self._timer += dt
        frame_duration = 1.0 / self.fps
        while self._timer >= frame_duration:
            self._timer -= frame_duration
            self._index += 1
            if self._index >= len(self.frames):
                if self.loop: self._index = 0
                else: self._index = len(self.frames) - 1

    @property
    def current_frame(self): return self.frames[self._index]

    def set_frames(self, frames, fps=None):
        self.frames = frames
        if fps is not None: self.fps = fps
        self._timer = 0.0
        self._index = 0