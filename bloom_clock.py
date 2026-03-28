#!/usr/bin/env python3
"""bloom_clock - Bloom clock for distributed systems."""
import sys, hashlib
class BloomClock:
    def __init__(self, size=64, k=3):
        self.size=size; self.k=k; self.bits=[0]*size; self.counter=0
    def _hashes(self, event):
        indices=[]
        for i in range(self.k):
            h=int(hashlib.sha256(f"{event}:{i}".encode()).hexdigest()[:8],16)
            indices.append(h%self.size)
        return indices
    def tick(self, event=""):
        self.counter+=1
        for idx in self._hashes(f"{self.counter}:{event}"): self.bits[idx]=max(self.bits[idx],self.counter)
    def merge(self, other):
        for i in range(self.size): self.bits[i]=max(self.bits[i],other.bits[i])
        self.counter=max(self.counter,other.counter)
    def happens_before(self, other):
        return all(self.bits[i]<=other.bits[i] for i in range(self.size)) and self.bits!=other.bits
    def __repr__(self): return f"BC(counter={self.counter},set={sum(1 for b in self.bits if b>0)})"
if __name__=="__main__":
    a=BloomClock(); b=BloomClock()
    a.tick("write_x"); a.tick("write_y")
    b.tick("read_x")
    b.merge(a); b.tick("write_z")
    print(f"A: {a}"); print(f"B: {b}")
    print(f"A happens-before B: {a.happens_before(b)}")
    print(f"B happens-before A: {b.happens_before(a)}")
