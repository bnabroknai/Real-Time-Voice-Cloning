from time import perf_counter as timer
from collections import OrderedDict
import numpy as np


class Profiler:
    def __init__(self, summarize_every=5, disabled=False):
        self.last_tick = timer()
        self.logs = OrderedDict()
        self.summarize_every = summarize_every
        self.disabled = disabled
        self.paused = False
        self.pause_time = 0
    
    def tick(self, name):
        if self.disabled or self.paused:
            return
        
        # Log the time needed to execute that function
        if not name in self.logs:
            self.logs[name] = []

        self.logs[name].append(timer() - self.last_tick)
        
        if len(self.logs[name]) >= self.summarize_every:
            self.summarize(name)
            self.logs[name].clear()

        self.reset_timer()
        
    def purge_logs(self):
        for name in self.logs:
            self.logs[name].clear()
    
    def reset_timer(self):
        self.last_tick = timer()

    def pause(self):
        if not self.paused:
            self.pause_time = timer()
            self.paused = True

    def resume(self):
        if self.paused:
            # Adjust last_tick to ignore the time spent paused
            self.last_tick += (timer() - self.pause_time)
            self.paused = False
    
    def summarize(self, name=None):
        if name:
            deltas = self.logs[name]
            if not deltas:
                return
            print("Average execution time for %s over %d steps: mean: %4.0fms   std: %4.0fms" %
                  (name, len(deltas), np.mean(deltas) * 1000, np.std(deltas) * 1000))
        else:
            print("\nExecution time summary:")
            name_msgs = ["%s (%d):" % (name, len(deltas)) for name, deltas in self.logs.items()]
            if not name_msgs:
                return
            pad = max(map(len, name_msgs))
            for name_msg, deltas in zip(name_msgs, self.logs.values()):
                if len(deltas) == 0:
                    continue
                print("  %s  mean: %4.0fms   std: %4.0fms" %
                      (name_msg.ljust(pad), np.mean(deltas) * 1000, np.std(deltas) * 1000))
        print("", flush=True)

class ProfilerContext:
    def __init__(self, profiler, name):
        self.profiler = profiler
        self.name = name

    def __enter__(self):
        self.profiler.reset_timer()
        return self

    def __exit__(self, type, value, traceback):
        self.profiler.tick(self.name)

