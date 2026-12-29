"""Arch, hall of the dungeon, hidden base: what is made by hand."""
# the binding rope runs around the hall
BANDS=[(lambda p,n:p[0]<27.5 and 38<p[2]<52 and abs(n[1])<.05 and -.1<p[1]<7,1.62,2.06,.0,.10)]
FIRES=[dict(id='below',p=[12.0, -6.2, 45.0],c=[1.0, 0.5, 0.2],e=5.0,r=9.0,flicker=0.6)]
