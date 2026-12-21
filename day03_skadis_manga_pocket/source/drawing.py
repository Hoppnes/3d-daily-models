"""
G03 - SKADIS Manga Pocket: A3 technical drawing (ISO first-angle, scale 1:2).
Usage: python drawing.py models/G03_Skadis_Manga_Pocket.stl drawings/G03_Skadis_Manga_Pocket_Drawing_EN
(writes <name>.pdf and <name>.png)
"""
import sys
import numpy as np, trimesh, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Circle
from matplotlib.collections import PolyCollection
plt.rcParams['font.family']='DejaVu Sans'; plt.rcParams['hatch.linewidth']=0.45
PT=72/25.4  # pt per mm
TK,TN=0.5*PT,0.25*PT
fig=plt.figure(figsize=(420/25.4,297/25.4)); ax=fig.add_axes([0,0,1,1])
ax.set_xlim(0,420); ax.set_ylim(0,297); ax.set_aspect('equal'); ax.axis('off')
K='#111111'
def line(pts,lw=TK,ls='-',c=K,z=3):
    p=np.asarray(pts); ax.plot(p[:,0],p[:,1],color=c,lw=lw,ls=ls,solid_capstyle='round',zorder=z)
HID=(0,(3,1.5)); CEN=(0,(10,2,2,2)); PHM=(0,(10,2,2,2,2,2))
def hidden(pts): line(pts,TN,HID)
def center(pts): line(pts,TN*0.8,CEN)
def text(x,y,s,fs=7,rot=0,ha='center',va='center',w='normal'):
    ax.text(x,y,s,fontsize=fs,rotation=rot,ha=ha,va=va,color=K,fontweight=w,zorder=6)
def arrow(tip,d):
    d=np.asarray(d,float); d/=np.linalg.norm(d); n=np.array([-d[1],d[0]])
    tip=np.asarray(tip,float); b=tip-d*2.5
    ax.add_patch(Polygon([tip,b+n*0.55,b-n*0.55],closed=True,fc=K,ec=K,lw=0.2,zorder=5))
def arc(cx,cy,r,a0,a1,n=40):
    a=np.radians(np.linspace(a0,a1,n)); return np.c_[cx+r*np.cos(a),cy+r*np.sin(a)]
FS=7.2
def hdim(x1,x2,y1,y2,yd,t,fs=FS,side=None):
    for x,y in [(x1,y1),(x2,y2)]:
        s=np.sign(yd-y); line([(x,y+s*1.0),(x,yd+s*1.5)],TN)
    span=abs(x2-x1); line([(x1,yd),(x2,yd)],TN)
    if span>9:
        arrow((x1,yd),(-1,0) if x1<x2 else (1,0)); arrow((x2,yd),(1,0) if x1<x2 else (-1,0))
        text((x1+x2)/2,yd+1.9,t,fs)
    else:
        lo,hi=min(x1,x2),max(x1,x2)
        arrow((lo,yd),(1,0)); arrow((hi,yd),(-1,0))
        line([(lo-4,yd),(hi+4,yd)],TN)
        if side=='l': text(lo-4.5,yd+1.9,t,fs,ha='right')
        else: text(hi+4.5,yd+1.9,t,fs,ha='left')
def vdim(y1,y2,x1,x2,xd,t,fs=FS,side=None):
    for x,y in [(x1,y1),(x2,y2)]:
        s=np.sign(xd-x); line([(x+s*1.0,y),(xd+s*1.5,y)],TN)
    span=abs(y2-y1); line([(xd,y1),(xd,y2)],TN)
    if span>9:
        arrow((xd,y1),(0,-1) if y1<y2 else (0,1)); arrow((xd,y2),(0,1) if y1<y2 else (0,-1))
        text(xd-1.9,(y1+y2)/2,t,fs,rot=90)
    else:
        lo,hi=min(y1,y2),max(y1,y2)
        arrow((xd,lo),(0,1)); arrow((xd,hi),(0,-1)); line([(xd,lo-4),(xd,hi+4)],TN)
        if side=='d': text(xd-1.9,lo-4.5,t,fs,rot=90,va='top')
        else: text(xd-1.9,hi+4.5,t,fs,rot=90,va='bottom')
def rdim(c,r,ang,t,L=9,fs=FS):
    a=np.radians(ang); d=np.array([np.cos(a),np.sin(a)]); p=np.asarray(c)+d*r
    line([c,p+d*L],TN); arrow(p,d)
    q=p+d*L; line([q,q+np.array([np.sign(d[0])*6,0])],TN)
    text(q[0]+np.sign(d[0])*6.5,q[1]+1.6,t,fs,ha='left' if d[0]>0 else 'right')
def stadium(cx,z0,z1,w=4.7):
    r=w/2; return np.r_[arc(cx,z0+r,r,180,360,20),arc(cx,z1-r,r,0,180,20),[[cx-r,z0+r]]]

# ---------- sheet frame ----------
ax.add_patch(Rectangle((20,10),390,277,fill=False,lw=0.7*PT,ec=K))
for x in np.linspace(20,410,9)[1:-1]: line([(x,287),(x,292)],TN); line([(x,5),(x,10)],TN)
S=0.5
HOOKX=[5.5,45.5]; HOOKZ=[(31.6,45.6),(71.6,85.6)]
# ---------- FRONT VIEW (X,Z) ----------
Fo=np.array([60,205]); F=lambda x,z: Fo+S*np.array([x,z])
FP=lambda pts: [F(*p) for p in pts]
outline=np.r_[[[0,0],[51,0],[51,97.2]],arc(31,97.2,20,0,90),arc(20,97.2,20,90,180),[[0,0]]]
line(FP(outline))
for x in (5,46): line(FP([(x,2),(x,75)]))
line(FP([(0,75),(5,75)])); line(FP([(46,75),(51,75)])); line(FP([(5,2),(46,2)]))
line(FP([(0,55),(5,55)]),TN); line(FP([(46,55),(51,55)]),TN)
for hx in HOOKX:
    for z0,z1 in HOOKZ: hidden(FP(stadium(hx,z0,z1)))
center(FP([(25.5,-4),(25.5,121)]))
hdim(*F(0,0)[:1],*F(51,0)[:1],F(0,0)[1],F(51,0)[1],F(0,-12)[1],'51')
hdim(F(0,0)[0],F(5,0)[0],F(0,0)[1],F(5,0)[1],F(0,-5)[1],'5',side='l')
vdim(F(0,0)[1],F(0,75)[1],F(0,0)[0],F(0,75)[0],F(-8,0)[0],'75')
vdim(F(0,0)[1],F(0,117.2)[1],F(0,0)[0],F(20,117.2)[0],F(-16,0)[0],'117.2')
vdim(F(0,0)[1],F(0,2)[1],F(51,0)[0],F(46,2)[0],F(60,0)[0],'2',side='d')
rdim(F(31,97.2),S*20,40,'R20',L=8)
text(*(F(25.5,-30)),'FRONT VIEW',8.5,w='bold')
# ---------- LEFT VIEW (first-angle: placed on the right), u = 160.5 - Y ----------
Lo=np.array([132,205]); L=lambda y,z: Lo+S*np.array([160.5-y,z])
LP=lambda pts: [L(*p) for p in pts]
side=np.r_[[[0,0],[0,55]],arc(20,55,20,180,90),[[145.5,75],[145.5,117.2],[150.5,117.2],[150.5,0],[0,0]]]
line(LP(side)); line(LP([(145.5,97.2),(150.5,97.2)]),TN)
hook=lambda z0:[(150.5,z0+6.5),(155.3,z0+6.5),(155.3,z0),(160.5,z0),(160.5,z0+14),(150.5,z0+14)]
for z0,_ in HOOKZ: line(LP(hook(z0)))
hidden(LP([(0,2),(145.5,2)])); hidden(LP([(145.5,2),(145.5,75)]))
hdim(L(160.5,0)[0],L(0,0)[0],L(160.5,31.6)[1]-S*31.6,L(0,0)[1],L(0,-12)[1],'160.5')
hdim(L(150.5,0)[0],L(145.5,0)[0],L(150.5,0)[1],L(145.5,0)[1],L(0,-5)[1],'5',side='r')
hdim(L(160.5,0)[0],L(150.5,0)[0],L(160.5,31.6)[1],L(150.5,0)[1],L(0,-5)[1],'10',side='l')
vdim(L(160.5,0)[1],L(160.5,31.6)[1],L(160.5,0)[0],L(160.5,31.6)[0],L(186,0)[0],'31.6')
vdim(L(160.5,31.6)[1],L(160.5,71.6)[1],L(160.5,31.6)[0],L(160.5,71.6)[0],L(186,0)[0],'40')
rdim(L(20,55),S*20,135,'R20',L=6)
# reference: wall height arc start
ax.add_patch(Circle(L(155.5,38.6),9.5,fill=False,lw=TN,ec=K,zorder=4)); text(*(L(155.5,38.6)+np.array([-9,11])),'A',9,w='bold')
text(*(L(80,-30)),'LEFT VIEW',8.5,w='bold')
# ---------- TOP VIEW (X,Y), back at top ----------
To=np.array([60,92]); T=lambda x,y: To+S*np.array([x,y])
TP=lambda pts: [T(*p) for p in pts]
line(TP([(0,0),(51,0),(51,150.5),(0,150.5),(0,0)]))
for x in (5,46): line(TP([(x,0),(x,145.5)]))
line(TP([(0,145.5),(51,145.5)]))
for hx in HOOKX: line(TP([(hx-2.35,150.5),(hx-2.35,160.5),(hx+2.35,160.5),(hx+2.35,150.5)]))
for x in (20,31): line(TP([(x,145.5),(x,150.5)]),TN)
line(TP([(0,20),(5,20)]),TN); line(TP([(46,20),(51,20)]),TN)
for hx in HOOKX: center(TP([(hx,147),(hx,164)]))
center(TP([(25.5,-1),(25.5,154)]))
hdim(T(0,0)[0],T(5.5,0)[0],T(0,150.5)[1],T(5.5,160.5)[1],T(0,170)[1],'5.5',side='l')
hdim(T(5.5,0)[0],T(45.5,0)[0],T(5.5,160.5)[1],T(45.5,160.5)[1],T(0,170)[1],'40')
hdim(T(5,0)[0],T(46,0)[0],T(5,0)[1],T(46,0)[1],T(0,-10)[1],'41')
vdim(T(51,0)[1],T(51,145.5)[1],T(51,0)[0],T(46,145.5)[0],T(62,0)[0],'145.5')
text(*(T(25.5,-30)),'TOP VIEW',8.5,w='bold')
# ---------- DETAIL A (2:1) hook profile ----------
D=2.0; Do=np.array([165,118]); A=lambda y,z: Do+D*np.array([160.5-y,z-28])
AP=lambda pts:[A(*p) for p in pts]
line(AP(hook(31.6)))
# plate fragment with break lines (hatched section)
yb=np.linspace(145.5,150.5,14)
wav=lambda z,rev=False: [(y,z+0.6*np.sin((y-145.5)/5*2*np.pi)) for y in (yb[::-1] if rev else yb)]
frag=AP(wav(29)+[(150.5,49)]+wav(49,True)[:-1]+[(145.5,29)])
frag=[A(*p) for p in wav(29)]+[A(*p) for p in wav(49,True)]
ax.add_patch(Polygon(frag,closed=True,fill=False,hatch='////',lw=0,ec=K,zorder=2))
line(AP([(150.5,29),(150.5,38.1)])); line(AP([(150.5,45.6),(150.5,49)]))
line(AP([(145.5,29),(145.5,49)])); line(AP(wav(29)),TN); line(AP(wav(49)),TN)
hdim(A(155.3,0)[0],A(150.5,0)[0],A(155.3,38.1)[1],A(150.5,38.1)[1],A(0,27)[1]-4,'4.8',side='r')
hdim(A(160.5,0)[0],A(155.3,0)[0],A(160.5,31.6)[1],A(155.3,31.6)[1],A(0,27)[1]-4,'5.2',side='l')
vdim(A(0,31.6)[1],A(0,45.6)[1],A(160.5,31.6)[0],A(160.5,45.6)[0],A(160.5,0)[0]-7,'14')
vdim(A(0,31.6)[1],A(0,38.1)[1],A(155.3,31.6)[0],A(152.9,38.1)[0],A(152.9,0)[0],'6.5')
text(Do[0]+17,Do[1]-14,'DETAIL A  (2:1)',8.5,w='bold'); text(Do[0]+17,Do[1]-18.5,'hook profile',6.5)
# ---------- DETAIL B (2:1) hook rear ----------
Bo=np.array([235,118]); B=lambda x,z: Bo+D*np.array([x-5.5,z-28])
line([B(*p) for p in stadium(5.5,31.6,45.6)])
center([B(5.5,29.5),B(5.5,47.7)]); center([B(2,33.95),B(9,33.95)])
hdim(B(3.15,0)[0],B(7.85,0)[0],B(3.15,31.6)[1],B(7.85,31.6)[1],B(0,27)[1]-4,'4.7',side='r')
vdim(B(0,31.6)[1],B(0,45.6)[1],B(3.15,31.6)[0],B(3.15,45.6)[0],B(3.15,0)[0]-7,'14')
rdim(B(5.5,43.25),2*2.35,40,'R2.35 (full round)',L=7,fs=6.5)
text(Bo[0]+2,Do[1]-14,'DETAIL B  (2:1)',8.5,w='bold'); text(Bo[0]+2,Do[1]-18.5,'hook, rear view',6.5)

# ---------- ISOMETRIC with phantom book ----------
m=trimesh.load(sys.argv[1])
v=np.array([1,1,-1])/np.sqrt(3); r=np.array([1,-1,0])/np.sqrt(2); u=np.array([1,1,2])/np.sqrt(6)
# view from front-left-top
def proj(P): P=np.atleast_2d(P); return np.c_[P@r,P@u]
tri=m.vertices[m.faces]; nrm=m.face_normals
vis=(nrm@v)<0; tri=tri[vis]; nrm=nrm[vis]
depth=(tri.mean(1)@v); order=np.argsort(-depth); tri=tri[order]; nrm=nrm[order]
book=np.array([[5.5,0.5,2],[45.5,145.5,212]])
allp=np.r_[m.vertices,[[x,y,z] for x in book[:,0] for y in book[:,1] for z in book[:,2]]]
P=proj(allp); lo,hi=P.min(0),P.max(0)
IS=1/2; region_c=np.array([340,178])
off=region_c-IS*(lo+hi)/2
light=np.array([-0.4,-0.7,0.9]); light/=np.linalg.norm(light)
sh=0.55+0.4*np.clip(nrm@light,0,1)
polys=[off+IS*proj(t) for t in tri]
cols=[(s*0.86,s*0.88,s*0.92) for s in sh]
ax.add_collection(PolyCollection(polys,facecolors=cols,edgecolors=cols,linewidths=0.25,zorder=2))
# feature edges (visible approx: only edges between a visible and an invisible face, or sharp edges of visible faces)
fe=m.face_adjacency_edges[m.face_adjacency_angles>np.radians(30)]
fa=m.face_adjacency[m.face_adjacency_angles>np.radians(30)]
visall=(m.face_normals@v)<0
for (a,b),(f1,f2) in zip(fe,fa):
    if visall[f1] or visall[f2]:
        p=off+IS*proj(m.vertices[[a,b]]); ax.plot(p[:,0],p[:,1],color='#333',lw=0.35,zorder=2.5)
bx=[[x,y,z] for x in book[:,0] for y in book[:,1] for z in book[:,2]]
import itertools
for i,j in itertools.combinations(range(8),2):
    if np.sum(np.abs(np.array(bx[i])-np.array(bx[j]))>0)==1:
        p=off+IS*proj(np.array([bx[i],bx[j]])); ax.plot(p[:,0],p[:,1],color='#2b5d9b',lw=0.35*PT,ls=PHM,zorder=4)
bt=off+IS*proj(np.array([[25.5,73,212]]))[0]
text(bt[0]+30,bt[1]+10,'BOOK (phantom)\n40 × 145 × 210',6.5,ha='left')
text(340,100,'ISOMETRIC VIEW  (1:2)',8.5,w='bold')

# ---------- NOTES ----------
notes=["NOTES",
"1. All dimensions in mm. General tolerance ±0.2 mm (FDM print).",
"2. Pocket 41 × 145.5 mm fits one book 40 × 145 × 210 mm, 'Climber' (German edition), 0.5 mm clearance per side.",
"3. Hooks fit the IKEA SKÅDIS pegboard, 40 × 40 mm pitch. Hook geometry identical to v1.",
"4. One book version of the v1 shelf for 4 books: pocket changed from 80 × 115 to 41 × 145.5, side walls raised from 50 to 75.",
"5. Print: PLA, 0.2 mm layers, 4 perimeters, ≥ 20 % infill, standing on its base."]
for i,s in enumerate(notes): text(25,50-i*5.2,s,7.5 if i==0 else 6.6,ha='left',w='bold' if i==0 else 'normal')

# ---------- TITLE BLOCK ----------
x0,y0,W,H=250,10,160,42
ax.add_patch(Rectangle((x0,y0),W,H,fill=False,lw=0.7*PT,ec=K,zorder=5))
line([(x0,y0+28),(x0+W,y0+28)],TN); line([(x0,y0+14),(x0+W,y0+14)],TN)
for xx in (x0+40,x0+80,x0+120): line([(xx,y0),(xx,y0+28)],TN)
text(x0+3,y0+37,'SKÅDIS MANGA POCKET FOR ONE BOOK',10.5,ha='left',w='bold')
text(x0+3,y0+31.5,"for 'Climber' (German edition), 40 × 145 × 210 mm",7,ha='left')
cells=[('DESIGNED BY','Hoppnes'),('DATE','18.12.2026'),('SCALE','1:2'),('SHEET','A3, 1 / 1'),
       ('MATERIAL','PLA'),('UNITS','mm'),('DWG NO.','SKD-MANGA-01'),('REV','A')]
for k,(a,b) in enumerate(cells):
    cx=x0+(k%4)*40; cy=y0+14 if k<4 else y0
    if k==7: continue
    text(cx+2,cy+11,a,5.2,ha='left'); text(cx+2,cy+5,b,8,ha='left',w='bold')
# projection symbol (first angle) in last cell
cx,cy=x0+120,y0
text(cx+2,cy+11,'PROJECTION',5.2,ha='left'); text(cx+2,cy+5.2,'ISO-E',6,ha='left')
sx,sy=cx+19,cy+6
ax.add_patch(Polygon([(sx,sy-1.6),(sx+7,sy-3.2),(sx+7,sy+3.2),(sx,sy+1.6)],closed=True,fill=False,lw=TN,ec=K))
center([(sx-1.5,sy),(sx+8.5,sy)])
ax.add_patch(Circle((sx+14,sy),3.2,fill=False,lw=TN,ec=K)); ax.add_patch(Circle((sx+14,sy),1.6,fill=False,lw=TN,ec=K))
center([(sx+10,sy),(sx+18,sy)]); center([(sx+14,sy-4.2),(sx+14,sy+4.2)])
text(x0+W-1,y0+H+2.5,'REV A',6,ha='right')

fig.savefig(sys.argv[2]+'.pdf')
fig.savefig(sys.argv[2]+'.png',dpi=200)
