"""Fixed public checkpoints for portal delivery; never carry command output."""
import sys

PHASES = ('prepare', 'network-create', 'config', 'build-test', 'up', 'http', 'outage', 'standalone', 'cleanup')


class PhaseTracker:
    def __init__(self, write):
        self.phase = 'prepare'
        self.write = write
        self.failure_recorded = False

    def enter(self, name):
        if name not in PHASES:
            raise ValueError('Unknown portal delivery phase')
        self.phase = name
        self.write('SYNKRO-PORTAL-DELIVERY-PHASE ' + name)

    def failed(self):
        if not self.failure_recorded:
            self.write('SYNKRO-PORTAL-DELIVERY-FAILURE ' + self.phase)
            self.failure_recorded = True


def phase_tracker(write=None):
    return PhaseTracker(write if write is not None else lambda line: print(line, file=sys.stderr, flush=True))
