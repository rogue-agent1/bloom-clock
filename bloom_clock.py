#!/usr/bin/env python3
"""Bloom clock — probabilistic vector clock for distributed systems."""
import sys,hashlib
class BloomClock:
    def __init__(self,node_id,m=64):
        self.node_id=node_id;self.m=m;self.bits=0;self.count=0
    def _hash(self,event):
        h=int(hashlib.sha256(f"{self.node_id}:{event}:{self.count}".encode()).hexdigest(),16)
        return h%self.m
    def tick(self,event=""):
        self.count+=1;pos=self._hash(event);self.bits|=(1<<pos);return self
    def merge(self,other):
        self.bits|=other.bits;self.count=max(self.count,other.count);return self
    def happens_before(self,other):
        return (self.bits & other.bits)==self.bits and self.bits!=other.bits
    def concurrent(self,other):
        return not self.happens_before(other) and not other.happens_before(self)
    def __repr__(self):
        return f"BC({self.node_id}, count={self.count}, bits={bin(self.bits)})"
def main():
    a=BloomClock("A");b=BloomClock("B")
    a.tick("write_x");a.tick("write_y")
    b.tick("write_z")
    print(f"A: {a}");print(f"B: {b}")
    print(f"A→B: {a.happens_before(b)}")
    print(f"Concurrent: {a.concurrent(b)}")
    # A sends to B
    b.merge(a);b.tick("read_x")
    print(f"\nAfter B merges A:")
    print(f"B: {b}")
    print(f"A→B: {a.happens_before(b)}")
if __name__=="__main__": main()
