"""Lay ticket PNGs on letter-size PDF pages, 8 per page (2x4) at exactly 3.5x2.5in with light cut guides.
usage: python3 -I sheet.py OUT.pdf a.png b.png ..."""
import sys
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
short='--short' in sys.argv; args=[x for x in sys.argv[1:] if x!='--short']
out,files=args[0],args[1:]
c=canvas.Canvas(out,pagesize=(8.5*inch,11*inch)); w,h=3.5*inch,(2 if short else 2.5)*inch
rows=5 if short else 4; per=2*rows  # short = standard 10-up business card sheet (0.75in sides, 0.5in top)
x0=(8.5*inch-2*w)/2; y0=11*inch-(11*inch-rows*h)/2
for i,f in enumerate(files):
    if i and i%per==0: c.showPage()
    j=i%per; x=x0+(j%2)*w; y=y0-(j//2+1)*h
    c.drawImage(f,x,y,w,h); 
    if not short: c.setLineWidth(0.25); c.setStrokeGray(0.75); c.rect(x,y,w,h)
c.save()
