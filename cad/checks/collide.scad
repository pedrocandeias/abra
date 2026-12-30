// Collision check: the intersection of two bodies at a given pose. Knuckles, pins
// and clearances are all modelled, so nothing is excluded. Empty = no collision.
// Driven by scripts/check.py.
include <../model.scad>

i = 0; j = 1; wa = 0; ta = 0;

// ta < 0: the trestle angle the coupling imposes at this wing angle
t = ta < 0 ? cpl_ta(wa) : ta;
intersection() { body(i, wa, t); body(j, wa, t); }
