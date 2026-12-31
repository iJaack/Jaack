"""WCAG contrast for palette strings or (r, g, b, alpha) tuples."""
import re

def parse(c):
    c=c.strip()
    m=re.match(r'rgba\((\d+),\s*(\d+),\s*(\d+),\s*([\d.]+)\)',c)
    if m: return tuple(int(m.group(i)) for i in (1,2,3))+(float(m.group(4)),)
    c=c.lstrip('#'); return (int(c[0:2],16),int(c[2:4],16),int(c[4:6],16),1.0)
def over(fg,bg):
    a=fg[3]; return tuple(fg[i]*a+bg[i]*(1-a) for i in range(3))+(1.0,)
def lum(c):
    def ch(v):
        v/=255; return v/12.92 if v<=0.04045 else ((v+0.055)/1.055)**2.4
    r,g,b=(ch(x) for x in c[:3]); return 0.2126*r+0.7152*g+0.0722*b
def ratio(fg,bg):
    bg=parse(bg) if isinstance(bg,str) else bg
    fg=over(parse(fg) if isinstance(fg,str) else fg,bg)
    a,b=sorted((lum(fg),lum(bg)),reverse=True); return (a+0.05)/(b+0.05)
