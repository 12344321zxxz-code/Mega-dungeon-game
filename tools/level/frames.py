"""Shapes that hand-made parts and the mason share. In a zone file: from frames import skip"""
import math,numpy as np
from shapely.geometry import Polygon,box as sbox
def frame_shape(c,w,h,r,wid): 
    j=sbox(c-w/2-wid*1.35,-.3,c+w/2+wid*1.35,h)
    return j.union(Polygon([(c+(w/2+wid)*math.cos(t),h+(max(r,.02)+wid)*math.sin(t)) for t in np.linspace(0,math.pi,24)])) if r>0 else sbox(c-w/2-wid*1.35,-.3,c+w/2+wid*1.35,h+wid)
def skip(ax,where,c,w,h,r=0.,wid=.32,tol=.3):
    """room for H.frame with the same numbers. ax 'x': the wall looks along x and c is a z value; ax 'z': the wall looks along z and c is an x value"""
    return ('wall',ax,where,tol,frame_shape(c,w,h,r,wid*.97))
