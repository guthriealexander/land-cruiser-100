"""Illustrative rolling pair for the 2006 2UZ-FE oil pump.

The 10/11 lobe count and orientation follow the inspection illustration
RM000000SJY002X. Eccentricity, contour and relief are estimated. These
profiles show the changing chambers, not dimensions for machining.
Both profiles are expressed in (vehicle Y, Z) relative to the crankshaft.
"""
import math
import numpy as np
N=10
E=3.15
SHELL=43.
def driver(t):
    return 31.7+3.14*np.cos(N*(t+math.pi*.5))

def contours():
    # Roll the driver in the driven frame over one complete tooth cycle.
    # Sweeping only the unrotated outline would cut into the opposite
    # flank at intermediate angles. There is one more pocket than lobe.
    tau=math.tau
    a=np.linspace(0,tau,32*(N+1),endpoint=False)
    t=np.linspace(0,tau,256*N,endpoint=False)
    y=driver(t)*np.exp(1j*t)
    rad=np.zeros_like(a)
    for phase in np.linspace(0,tau,221,endpoint=False):
        q=y*np.exp(1j*phase/N)-1j*E*np.exp(-1j*phase)
        np.maximum(rad,np.interp(a,np.angle(q),np.abs(q),period=tau),out=rad)
    rad+=.136
    u=np.linspace(0,tau,N*32,endpoint=False)
    return (np.c_[driver(u)*np.cos(u),driver(u)*np.sin(u)],
            np.c_[rad*np.cos(a),E+rad*np.sin(a)])
