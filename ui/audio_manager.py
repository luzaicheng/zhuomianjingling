# ui/audio_manager.py
import pygame
import os
import time
import threading

class AudioManager:
    def __init__(self, audio_dir="assets/audio"):
        self.enabled = False
        self.is_ready = False
        self.sounds = {}
        self.last_play_time = {}
        self.audio_dir = audio_dir
        self.volumes = {"click": 0.4, "eat": 0.5, "sleep": 0.3}
        threading.Thread(target=self._init_audio, daemon=True).start()

    def _init_audio(self):
        try:
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            # 👇 核心修复：分配8个通道，防止 sleep 循环播放时抢占 eat 的通道
            pygame.mixer.set_num_channels(8)
            self.enabled = True
        except Exception as e:
            print(f"[AudioManager] 混音器初始化失败: {e}")
            self.enabled = False
            return

        for name in ["click", "eat", "sleep"]:
            path = os.path.join(self.audio_dir, f"{name}.wav")
            if os.path.exists(path):
                try:
                    snd = pygame.mixer.Sound(path)
                    snd.set_volume(self.volumes.get(name, 0.5))
                    self.sounds[name] = snd
                    print(f"[AudioManager] ✅ 成功加载音效: {name}.wav")
                except Exception as e:
                    print(f"[AudioManager] ❌ 音效 {name}.wav 加载失败: {e}")
            else:
                print(f"[AudioManager] ⚠️ 找不到音效文件: {path}")
        self.is_ready = True
        print("[AudioManager] 音频系统初始化完毕！")

    def play(self, name, cooldown=0.1, loops=0):
        if not self.is_ready or not self.enabled or name not in self.sounds:
            return
        now = time.time()
        if loops == 0:
            if now - self.last_play_time.get(name, 0) < cooldown:
                return
            self.last_play_time[name] = now
        try:
            self.sounds[name].play(loops=loops)
        except Exception as e:
            pass