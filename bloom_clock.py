#!/usr/bin/env python3
"""Bloom clock — probabilistic causal ordering. Zero dependencies."""
import hashlib

class BloomClock:
    def __init__(self, size=64):
        self.size = size
        self.bits = [0] * size
    def _hashes(self, event, k=3):
        indices = []
        for i in range(k):
            h = hashlib.md5(f"{event}:{i}".encode()).hexdigest()
            indices.append(int(h, 16) % self.size)
        return indices
    def tick(self, event):
        for idx in self._hashes(event):
            self.bits[idx] = max(self.bits[idx] + 1, self.bits[idx])
    def merge(self, other):
        result = BloomClock(self.size)
        result.bits = [max(a, b) for a, b in zip(self.bits, other.bits)]
        return result
    def happened_before(self, other):
        return all(a <= b for a, b in zip(self.bits, other.bits)) and \
               any(a < b for a, b in zip(self.bits, other.bits))
    def concurrent(self, other):
        return not self.happened_before(other) and not other.happened_before(self)

def test():
    a = BloomClock(32); b = BloomClock(32)
    a.tick("event1"); a.tick("event2")
    b_merged = b.merge(a)
    b_merged.tick("event3")
    assert a.happened_before(b_merged), "a should happen before merged b"
    assert not b_merged.happened_before(a)
    c = BloomClock(32); c.tick("eventX")
    assert a.concurrent(c) or c.concurrent(a), "Independent clocks should be concurrent"
    print("Bloom clock tests passed!")

if __name__ == "__main__":
    test()
