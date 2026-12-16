"""Two-panel director/actor cycle, with explicit RAG and strong solid colors.

Run: python3 docs/figures/build_story_generation_cycle_v6.py
The existing character illustration is embedded unchanged. All labels, models,
data blocks, and arrows remain native editable vector elements.
"""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, PathPatch, Polygon, Circle
from matplotlib.path import Path as MplPath
from matplotlib.font_manager import FontProperties

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
FONT=Path.home()/'Library/Fonts'
FR=FontProperties(fname=FONT/'Pretendard-Regular.otf')
FB=FontProperties(fname=FONT/'Pretendard-SemiBold.otf')
matplotlib.rcParams.update({'svg.fonttype':'none','pdf.fonttype':3,'svg.image_inline':True,
                           'axes.unicode_minus':False})
W,H=278,150
fig=plt.figure(figsize=(278/25.4,131.25/25.4),facecolor='white')
ax=fig.add_axes([0,0,1,1]); ax.set(xlim=(0,W),ylim=(H,0)); ax.axis('off')

INK='#172839'; MUTED='#505D68'; RULE='#B7C0C7'
NAVY='#102D49'; BLUE='#075CAD'; TEAL='#007F72'; ORANGE='#E77A14'
GRAY='#5A636B'; WHITE='#FFFFFF'
texts=[]

def txt(x,y,s,size=10,bold=False,color=INK,ha='left',bg=None,z=7):
    t=ax.text(x,y,s,fontsize=size,fontproperties=FB if bold else FR,
              color=color,ha=ha,va='center',linespacing=1.25,zorder=z,
              bbox=None if bg is None else {'facecolor':bg,'edgecolor':'none','pad':1.9})
    texts.append(t); return t

def box(x,y,w,h,edge=RULE,fill=WHITE,lw=1,r=1,z=2):
    p=FancyBboxPatch((x,y),w,h,boxstyle=f'round,pad=0,rounding_size={r}',
                    edgecolor=edge,facecolor=fill,lw=lw,zorder=z)
    ax.add_patch(p); return p

def path(points,color=INK,lw=1.05,head=False,dash=False,z=3):
    pp=MplPath(points,[MplPath.MOVETO]+[MplPath.LINETO]*(len(points)-1))
    if head:
        p=FancyArrowPatch(path=pp,arrowstyle='-|>',mutation_scale=10.5,
                         color=color,lw=lw,linestyle=(0,(4,2.5)) if dash else 'solid',zorder=z)
    else:
        p=PathPatch(pp,facecolor='none',edgecolor=color,lw=lw,
                    linestyle=(0,(4,2.5)) if dash else 'solid',zorder=z)
    ax.add_patch(p); return p

def arrow(points,**kw): return path(points,head=True,**kw)
def dot(x,y,color=INK): ax.add_patch(Circle((x,y),.58,color=color,zorder=5))

def page(x,y,w=6,h=9,color=TEAL,mark=None):
    box(x,y,w,h,color,WHITE,lw=.7,r=.15,z=4)
    if mark: txt(x+w/2,y+h/2,mark,8.2,True,color,ha='center',z=6)
    else:
        for yy in [y+2.3,y+4.3,y+6.3]:
            path([(x+1,yy),(x+w-1,yy)],color=color,lw=.65,z=5)

def stack(x,y,w=7,h=10,color=TEAL,mark=None):
    page(x+2,y-2,w,h,color)
    page(x+1,y-1,w,h,color)
    page(x,y,w,h,color,mark)

def retrieval(x,y,w,h,title,sub=None):
    verts=[(x+2,y),(x+w-2,y),(x+w,y+h/2),(x+w-2,y+h),(x+2,y+h),(x,y+h/2)]
    ax.add_patch(Polygon(verts,closed=True,facecolor=ORANGE,edgecolor=INK,lw=.9,zorder=3))
    txt(x+w/2,y+h*(.34 if sub else .5),title,10.2,True,INK,ha='center')
    if sub: txt(x+w/2,y+h*.74,sub,9.2,color=INK,ha='center')

def chip(x,y,w,h,s,color,filled=False):
    box(x,y,w,h,color,color if filled else WHITE,lw=1.1,r=.6)
    txt(x+w/2,y+h/2,s,9.8,True,WHITE if filled else color,ha='center')

# Two role panels; solid model bars are visually distinct from prompt data.
txt(5,7,'(a) 무대감독: 장면을 구성',12.3,True,NAVY)
txt(105,7,'(b) 배우: 인물별 RAG와 순차 연기',12.3,True,NAVY)

# Director data: world retrieval is active in all experimental conditions.
box(5,17,77,21,BLUE,WHITE,lw=.85)
stack(9,23,6,10,BLUE)
txt(20,24,'세계 자료',10,True,BLUE)
txt(20,31,'7항목',9.8,color=BLUE)
retrieval(40,21,21,12,'BM25')
arrow([(36,27),(40,27)],color=BLUE)
stack(70,23,6,10,BLUE,mark='3')
arrow([(61,27),(70,27)],color=BLUE)
txt(43.5,41,'검색 질의: 직전 장면의 결과',9.1,color=MUTED,ha='center')

for x,w,s in [
    (5,22,'지난 이야기\n달력·규칙'),
    (31,24,'이전 장면\n상황·결과·시간'),
    (59,23,'세계 자료\n3개'),
]:
    chip(x,49,w,13,s,BLUE)
    arrow([(x+w/2,62),(x+w/2,67)],color=BLUE)
arrow([(75,38),(75,45),(70.5,45),(70.5,49)],color=BLUE)

# Closing and opening are separate calls of the same director, grouped by role.
box(5,67,77,30,NAVY,NAVY,lw=1.25,r=1.4)
txt(43.5,73,'무대감독 LLM',12.2,True,WHITE,ha='center')
txt(43.5,79.5,'Claude Fable 5.2 · 열기/닫기 별도 호출',9.5,color=WHITE,ha='center')
txt(43.5,87.2,'결과 정리  →  다음 장면 설정',11,True,WHITE,ha='center')
txt(43.5,93,'결과·경과 시간·상태 변화·미해결 사항 갱신',9.2,color=WHITE,ha='center')
arrow([(43.5,97),(43.5,104)],color=BLUE,lw=1.2)
box(5,104,77,18,BLUE,WHITE,lw=1.1)
txt(8,109,'장면 설정',10.4,True,BLUE)
txt(8,117,'때  ·  곳  ·  등장인물  ·  상황',10.8,True,BLUE)

# Actor-specific RAG: the current scene is both a query and a prompt component.
box(105,17,48,21,TEAL,WHITE,lw=1.05)
stack(109,23,7,10,TEAL)
txt(121,23,'시대 사실 28항목',9.8,True,TEAL)
txt(121,29,'→ 인물별 서술 77개',9.6,True,TEAL)
txt(129,35,'신분에 따른 열람 범위',9.3,color=MUTED,ha='center')
retrieval(168,20,35,15,'BM25 검색','장면당 1회 · 인물별')
arrow([(153,27.5),(168,27.5)],color=TEAL,lw=1.2)
box(219,17,44,21,TEAL,WHITE,lw=1.05)
stack(223,23,7,10,TEAL,mark='K')
txt(236,24,'검색 자료 K',10.1,True,TEAL)
txt(236,31,'인물마다 3개',9.8,True,TEAL)
arrow([(203,27.5),(219,27.5)],color=TEAL,lw=1.2)

# Outgoing scene path branches only once, to retrieval and to the actor prompt.
path([(82,113),(95,113),(95,43)],color=BLUE,lw=1.35)
arrow([(95,43),(185.5,43),(185.5,35)],color=BLUE,lw=1.35)
txt(142,43,'장면 서술을 검색 질의로 사용',9.6,True,BLUE,ha='center',bg=WHITE)
arrow([(95,55.5),(105,55.5)],color=BLUE,lw=1.35)
dot(95,55.5,BLUE)

for x,s,c,filled in [
    (105,'현재\n장면',BLUE,True),
    (137,'성격·처지\n아는 것¹',NAVY,False),
    (169,'지난 이야기\n자기 장면 기억',NAVY,False),
    (201,'검색 자료\nK · 3개¹',TEAL,True),
    (233,'앞선 배우의\n발화·행동',NAVY,False),
]:
    chip(x,49,30,13,s,c,filled)
    path([(x+15,62),(x+15,65)],color=c)
arrow([(241,38),(241,43),(216,43),(216,49)],color=TEAL,lw=1.2)

# The five prompt components join one inlet of the actor model.
path([(120,65),(248,65)],color=NAVY,lw=1)
for x in [120,152,184,216,248]: dot(x,65,NAVY)
arrow([(149.5,65),(149.5,70)],color=NAVY,lw=1.1)

# Portraits first, model description below; three return fields align on the right.
box(105,70,89,54,NAVY,NAVY,lw=1.25,r=1.4)
box(108,73,83,32,WHITE,WHITE,lw=0,r=.8)
im=mpimg.imread(HERE/'assets/character_cast.png')
ax.imshow(im,extent=(110,189,99.3333,73),aspect='auto',zorder=3)
for x,name in zip([119.875,139.625,159.375,179.125],['변학도','춘향','이몽룡','월매']):
    txt(x,102.2,name,9,True,NAVY,ha='center')
txt(149.5,110,'배우 LLM · Claude Sonnet 5.5',11.5,True,WHITE,ha='center')
txt(149.5,116,'배역별 독립 호출 · 장면당 1~3명',9.8,True,WHITE,ha='center')
txt(149.5,121,'앞선 발화·행동을 보고 순차 2회 응답',9.5,color=WHITE,ha='center')

for y,title,body,privacy,color in [
    (71,'말','인물이 말하는 대사','공개',NAVY),
    (89,'행동','인물이 취하는 행동','공개',NAVY),
    (107,'속마음','자기 기억 · 분석용 기록','비공개',GRAY),
]:
    arrow([(194,y+7.5),(205,y+7.5)],color=color,lw=1.1)
    box(205,y,58,15,color,WHITE,lw=1.05)
    txt(209,y+4.2,title,10.8,True,color)
    txt(259.5,y+4.2,privacy,8.6,True,color,ha='right')
    txt(209,y+10.6,body,9.7,color=color)

# Only speech and action join this public channel; private inner text has no port.
path([(263,78.5),(267,78.5),(267,96.5),(263,96.5)],color=NAVY,lw=1.1)
arrow([(267,78.5),(267,55.5),(263,55.5)],color=NAVY,lw=1.1)
dot(267,78.5,NAVY)
arrow([(267,96.5),(273,96.5),(273,135),(2,135),(2,82),(5,82)],color=NAVY,lw=1.35)
dot(267,96.5,NAVY)
txt(110,135,'말·행동 반환 → 결과 정리 → 다음 장면 설정  ·  총 15장면',10.2,True,
    NAVY,ha='center',bg=WHITE)
txt(5,129,'첫 장면의 상황은 연구팀이 고정',9.2,color=MUTED)
txt(139,144,'¹ A: 지식 없음   B: 관련도 검색   C: 반복 감점·기능 다양화   C+전파: 들은 사실 저장',9.3,
    color=MUTED,ha='center')

fig.canvas.draw()
renderer=fig.canvas.get_renderer()
outside=[]
for t in texts:
    bb=t.get_window_extent(renderer).transformed(ax.transData.inverted())
    if min(bb.x0,bb.y0)<0 or bb.x1>W or bb.y1>H:
        outside.append({'text':t.get_text(),'bounds':[bb.x0,bb.y0,bb.x1,bb.y1]})
if outside: raise RuntimeError(outside)

base=HERE/'story_generation_cycle_v6'
fig.savefig(base.with_suffix('.svg'),dpi=450,facecolor=WHITE)
fig.savefig(base.with_suffix('.png'),dpi=450,facecolor=WHITE)
pdf=ROOT/'output/pdf/story_generation_cycle_v6.pdf'
fig.savefig(pdf,dpi=450,facecolor=WHITE,
            metadata={'Title':'무대감독과 배우가 교대하는 RAG 기반 이야기 생성','Author':'Story4AI'})
print(json.dumps({'png':str(base.with_suffix('.png')),'svg':str(base.with_suffix('.svg')),
                  'pdf':str(pdf),'size_mm':[278,131.25]},ensure_ascii=False))
