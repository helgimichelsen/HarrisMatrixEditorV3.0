
import json,csv,tkinter as tk
from tkinter import filedialog,messagebox,simpledialog
from pathlib import Path
from collections import defaultdict
APP_TITLE='Harris Matrix Editor 3.0'
TYPE_COLORS={'Deposit':'#F6E3A1','Cut':'#E88B8B','Fill':'#F2B66D','Structural':'#9FC4E8','Natural':'#D8D8D8','Same context':'#F3B6C4','Unknown':'#EFEFEF'}
BOX_W,BOX_H=104,38
SAMPLE={'nodes':[{'id':'T','label':'T','type':'Unknown','x':520,'y':40},{'id':'F1','label':'F1','type':'Deposit','x':520,'y':100},{'id':'F8=F29','label':'F8=F29','type':'Same context','x':520,'y':190},{'id':'F21','label':'F21\n(kollaps)','type':'Deposit','x':430,'y':300,'note':'Kollapslag'},{'id':'F14','label':'F14\n(bygning)','type':'Structural','x':590,'y':300,'group':'Bygning F14'},{'id':'F22','label':'F22\n(stenrække)','type':'Structural','x':760,'y':300,'group':'F22 stenrække'},{'id':'Unexcavated','label':'Unexcavated','type':'Natural','x':500,'y':500,'w':180}], 'edges':[['T','F1'],['F1','F8=F29'],['F8=F29','F21'],['F21','F14'],['F21','F22'],['F14','Unexcavated'],['F22','Unexcavated']], 'groups':[{'name':'Bygning F14','x':390,'y':260,'w':330,'h':130},{'name':'F22 stenrække','x':740,'y':260,'w':210,'h':130}], 'phases':[{'name':'Fase 2','y':260},{'name':'Fase 1','y':450}]}
class HarrisApp(tk.Tk):
 def __init__(s):
  super().__init__(); s.title(APP_TITLE); s.geometry('1380x900'); s.nodes={}; s.edges=[]; s.groups=[]; s.phases=[]; s.selected=None; s.drag=(0,0); s.filename=None; s.show_phases=tk.BooleanVar(value=True); s.show_groups=tk.BooleanVar(value=True); s.ui(); s.load(SAMPLE)
 def ui(s):
  top=tk.Frame(s); top.pack(fill=tk.X)
  for t,c in [('Ny',s.new),('Åbn JSON',s.open),('Gem',s.save),('Gem som',s.saveas),('Import CSV',s.import_csv),('Tilføj boks',s.add_node),('Tilføj relation',s.add_edge),('Tilføj gruppe',s.add_group),('Tilføj fase',s.add_phase),('Slet valgt',s.delete_selected),('Auto-layout',s.auto_layout),('Kontroller matrix',s.validate_show),('Rapport',s.save_report),('Eksport SVG',s.export_svg)]: tk.Button(top,text=t,command=c).pack(side=tk.LEFT,padx=2,pady=2)
  tk.Checkbutton(top,text='Faser',variable=s.show_phases,command=s.draw).pack(side=tk.LEFT); tk.Checkbutton(top,text='Grupper',variable=s.show_groups,command=s.draw).pack(side=tk.LEFT)
  tk.Label(s,text='Træk bokse. Dobbeltklik = rediger. Relation: yngre/øverst → ældre/nederst.').pack(anchor='w')
  s.canvas=tk.Canvas(s,bg='white',scrollregion=(0,0,2400,1800)); s.canvas.pack(side=tk.LEFT,fill=tk.BOTH,expand=True)
  y=tk.Scrollbar(s,orient=tk.VERTICAL,command=s.canvas.yview); y.pack(side=tk.RIGHT,fill=tk.Y); x=tk.Scrollbar(s,orient=tk.HORIZONTAL,command=s.canvas.xview); x.pack(side=tk.BOTTOM,fill=tk.X); s.canvas.configure(yscrollcommand=y.set,xscrollcommand=x.set)
  s.canvas.bind('<ButtonPress-1>',s.press); s.canvas.bind('<B1-Motion>',s.motion); s.canvas.bind('<Double-Button-1>',s.double)
 def load(s,d): s.nodes={n['id']:dict(n) for n in d.get('nodes',[])}; s.edges=[tuple(e) for e in d.get('edges',[])]; s.groups=list(d.get('groups',[])); s.phases=list(d.get('phases',[])); s.draw()
 def data(s): return {'nodes':list(s.nodes.values()),'edges':[list(e) for e in s.edges],'groups':s.groups,'phases':s.phases}
 def draw(s):
  s.canvas.delete('all')
  if s.show_phases.get():
   for p in s.phases: y=p['y']; s.canvas.create_line(10,y,2300,y,dash=(5,5),fill='#777'); s.canvas.create_text(20,y-8,text=p.get('name','Fase'),anchor='sw',font=('Arial',12,'bold'),fill='#555')
  if s.show_groups.get():
   for g in s.groups: s.canvas.create_rectangle(g['x'],g['y'],g['x']+g['w'],g['y']+g['h'],outline='#4B7DBA',dash=(6,4),width=2); s.canvas.create_text(g['x']+8,g['y']+16,text=g.get('name',''),anchor='w',fill='#245A9A',font=('Arial',10,'bold'))
  for a,b in s.edges:
   if a in s.nodes and b in s.nodes: s.edge(s.nodes[a],s.nodes[b])
  for n in s.nodes.values(): s.node(n)
  s.legend()
 def edge(s,a,b):
  aw,ah=a.get('w',BOX_W),a.get('h',BOX_H); bw,bh=b.get('w',BOX_W),b.get('h',BOX_H); x1,y1=a['x']+aw/2,a['y']+ah; x2,y2=b['x']+bw/2,b['y']; mid=(y1+y2)/2; s.canvas.create_line(x1,y1,x1,mid,x2,mid,x2,y2,width=2,fill='black')
 def node(s,n):
  x,y,w,h=n['x'],n['y'],n.get('w',BOX_W),n.get('h',BOX_H); col=TYPE_COLORS.get(n.get('type','Unknown'),TYPE_COLORS['Unknown']); outline='red' if n['id']==s.selected else 'black'; s.canvas.create_rectangle(x,y,x+w,y+h,fill=col,outline=outline,width=2,tags=('node',n['id'])); s.canvas.create_text(x+w/2,y+h/2,text=n.get('label',n['id']),font=('Arial',10,'bold'),tags=('node',n['id']));
  if n.get('note'): s.canvas.create_text(x+w+6,y+h/2,text='*',anchor='w',font=('Arial',12,'bold'),fill='#555')
 def legend(s):
  x,y=25,25; s.canvas.create_rectangle(x-10,y-10,x+205,y+220,fill='white',outline='#ccc'); s.canvas.create_text(x,y,text='Feature Type',anchor='nw',font=('Arial',12,'bold'))
  for i,(k,c) in enumerate(TYPE_COLORS.items()): yy=y+28+i*24; s.canvas.create_rectangle(x,yy,x+24,yy+16,fill=c,outline='black'); s.canvas.create_text(x+32,yy+8,text=k,anchor='w',font=('Arial',10))
  s.canvas.create_text(x,y+205,text='* note/kommentar',anchor='w',font=('Arial',9),fill='#555')
 def hit(s,e):
  x,y=s.canvas.canvasx(e.x),s.canvas.canvasy(e.y)
  for item in reversed(s.canvas.find_overlapping(x,y,x,y)):
   tags=s.canvas.gettags(item)
   if 'node' in tags:
    for t in tags:
     if t in s.nodes: return t
  return None
 def press(s,e): s.selected=s.hit(e); s.drag=(s.canvas.canvasx(e.x)-s.nodes[s.selected]['x'],s.canvas.canvasy(e.y)-s.nodes[s.selected]['y']) if s.selected else (0,0); s.draw()
 def motion(s,e):
  if not s.selected: return
  x,y=s.canvas.canvasx(e.x),s.canvas.canvasy(e.y); dx,dy=s.drag; s.nodes[s.selected]['x']=round(x-dx); s.nodes[s.selected]['y']=round(y-dy); s.draw()
 def double(s,e):
  nid=s.hit(e)
  if not nid: return
  n=s.nodes[nid]; label=simpledialog.askstring('Label','Label:',initialvalue=n.get('label',nid),parent=s)
  if label is None: return
  typ=simpledialog.askstring('Feature Type','Deposit / Cut / Fill / Structural / Natural / Same context / Unknown:',initialvalue=n.get('type','Unknown'),parent=s)
  if typ is None: return
  note=simpledialog.askstring('Note','Note/kommentar:',initialvalue=n.get('note',''),parent=s)
  n['label'],n['type'],n['note']=label,typ,note or ''; s.draw()
 def new(s): s.filename=None; s.load({'nodes':[],'edges':[],'groups':[],'phases':[]})
 def open(s):
  p=filedialog.askopenfilename(filetypes=[('Harris JSON','*.json'),('All files','*.*')])
  if p: s.filename=p; s.load(json.load(open(p,encoding='utf-8')))
 def save(s):
  if not s.filename: return s.saveas()
  json.dump(s.data(),open(s.filename,'w',encoding='utf-8'),ensure_ascii=False,indent=2); messagebox.showinfo('Gemt',s.filename)
 def saveas(s):
  p=filedialog.asksaveasfilename(defaultextension='.json',filetypes=[('Harris JSON','*.json')])
  if p: s.filename=p; s.save()
 def add_node(s):
  nid=simpledialog.askstring('Ny boks','Context ID:',parent=s)
  if not nid: return
  if nid in s.nodes: messagebox.showerror('Fejl','Context findes allerede.'); return
  typ=simpledialog.askstring('Feature Type','Type:',initialvalue='Deposit',parent=s) or 'Deposit'; s.nodes[nid]={'id':nid,'label':nid,'type':typ,'x':300,'y':300}; s.draw()
 def add_edge(s):
  a=simpledialog.askstring('Relation','Yngre/øverst:',parent=s); b=simpledialog.askstring('Relation','Ældre/nederst:',parent=s)
  if not a or not b: return
  if a not in s.nodes or b not in s.nodes: messagebox.showerror('Fejl','Begge bokse skal findes.'); return
  if s.would_cycle(a,b): messagebox.showerror('Harris-regel','Relationen vil skabe en cirkel.'); return
  s.edges.append((a,b)); s.draw()
 def add_group(s):
  name=simpledialog.askstring('Gruppe','Navn:',parent=s)
  if name: s.groups.append({'name':name,'x':250,'y':250,'w':300,'h':160}); s.draw()
 def add_phase(s):
  name=simpledialog.askstring('Fase','Navn:',initialvalue='Fase',parent=s); y=simpledialog.askinteger('Fase','Y-position:',initialvalue=400,parent=s)
  if name and y is not None: s.phases.append({'name':name,'y':y}); s.draw()
 def delete_selected(s):
  if not s.selected: return
  nid=s.selected; del s.nodes[nid]; s.edges=[e for e in s.edges if nid not in e]; s.selected=None; s.draw()
 def graph(s):
  g=defaultdict(list)
  for a,b in s.edges: g[a].append(b)
  return g
 def would_cycle(s,a,b):
  g=s.graph(); g[a].append(b); stack=[b]; seen=set()
  while stack:
   n=stack.pop()
   if n==a: return True
   if n in seen: continue
   seen.add(n); stack += g.get(n,[])
  return False
 def validate(s):
  problems=[]; warnings=[]; g=s.graph(); temp=set(); perm=set()
  for a,b in s.edges:
   if a not in s.nodes: problems.append(f'Relation fra ukendt context: {a}')
   if b not in s.nodes: problems.append(f'Relation til ukendt context: {b}')
  def visit(n,path):
   if n in temp: problems.append('Cirkulær relation: '+' → '.join(path+[n])); return
   if n in perm: return
   temp.add(n)
   for m in g.get(n,[]): visit(m,path+[n])
   temp.remove(n); perm.add(n)
  for n in s.nodes: visit(n,[])
  for nid,n in s.nodes.items():
   typ=n.get('type','Unknown')
   if typ=='Fill':
    rel=[a for a,b in s.edges if b==nid]+[b for a,b in s.edges if a==nid]
    if not any(s.nodes.get(r,{}).get('type')=='Cut' for r in rel): warnings.append(f'{nid}: Fill uden direkte relation til Cut.')
   if typ=='Cut' and any(s.nodes.get(b,{}).get('type')=='Fill' for a,b in s.edges if a==nid): warnings.append(f'{nid}: Cut ligger over Fill; kontroller relationen.')
   if typ=='Natural' and any(a==nid for a,b in s.edges): warnings.append(f'{nid}: Natural ligger over andre contexts.')
   if typ=='Unknown': warnings.append(f'{nid}: Feature Type er Unknown.')
  for a,b in s.edges:
   if a in s.nodes and b in s.nodes and s.nodes[a]['y']>s.nodes[b]['y']: warnings.append(f'{a} er yngre end {b}, men ligger grafisk lavere.')
  return problems,warnings
 def validate_show(s):
  p,w=s.validate(); msg=[]
  if not p and not w: msg=['✓ Ingen problemer fundet.']
  if p: msg.append('FEJL:'); msg += ['  • '+x for x in p]
  if w: msg.append('ADVARSLER:'); msg += ['  • '+x for x in w]
  (messagebox.showerror if p else messagebox.showwarning if w else messagebox.showinfo)('Harris-kontrol','\n'.join(msg))
 def save_report(s):
  p,w=s.validate(); out=filedialog.asksaveasfilename(defaultextension='.txt',filetypes=[('Text','*.txt')])
  if not out: return
  lines=['Harris Matrix Validation Report','='*32,'',f'Kontekster: {len(s.nodes)}',f'Relationer: {len(s.edges)}','','FEJL:']; lines += ['- '+x for x in p] if p else ['Ingen']; lines += ['','ADVARSLER:']; lines += ['- '+x for x in w] if w else ['Ingen']; Path(out).write_text('\n'.join(lines),encoding='utf-8'); messagebox.showinfo('Rapport gemt',out)
 def auto_layout(s):
  parents=defaultdict(list)
  for a,b in s.edges: parents[b].append(a)
  memo={}
  def lvl(n,seen=frozenset()):
   if n in memo: return memo[n]
   v=0 if not parents[n] or n in seen else 1+max(lvl(p,seen|{n}) for p in parents[n]); memo[n]=v; return v
  buckets=defaultdict(list)
  for n in s.nodes: buckets[lvl(n)].append(n)
  for lev,arr in buckets.items():
   arr.sort()
   for i,nid in enumerate(arr): s.nodes[nid]['x']=240+i*140; s.nodes[nid]['y']=80+lev*90
  s.draw()
 def import_csv(s):
  p=filedialog.askopenfilename(filetypes=[('CSV','*.csv')])
  if not p: return
  rows=list(csv.DictReader(open(p,encoding='utf-8-sig')))
  for i,r in enumerate(rows):
   nid=r.get('id') or r.get('Context') or r.get('context')
   if nid: s.nodes[nid]={'id':nid,'label':r.get('label',nid),'type':r.get('type',r.get('Feature Type','Unknown')),'x':260+(i%8)*140,'y':100+(i//8)*90}
  s.draw()
 def export_svg(s):
  p=filedialog.asksaveasfilename(defaultextension='.svg',filetypes=[('SVG','*.svg')])
  if p: Path(p).write_text(s.to_svg(),encoding='utf-8'); messagebox.showinfo('Eksporteret',p)
 def to_svg(s):
  parts=['<svg xmlns="http://www.w3.org/2000/svg" width="2400" height="1800" viewBox="0 0 2400 1800"><rect width="100%" height="100%" fill="white"/>']
  for a,b in s.edges:
   if a in s.nodes and b in s.nodes:
    na,nb=s.nodes[a],s.nodes[b]; aw,ah=na.get('w',BOX_W),na.get('h',BOX_H); bw,bh=nb.get('w',BOX_W),nb.get('h',BOX_H); x1,y1=na['x']+aw/2,na['y']+ah; x2,y2=nb['x']+bw/2,nb['y']; mid=(y1+y2)/2; parts.append(f'<polyline points="{x1},{y1} {x1},{mid} {x2},{mid} {x2},{y2}" fill="none" stroke="black" stroke-width="2"/>')
  for n in s.nodes.values():
   x,y,w,h=n['x'],n['y'],n.get('w',BOX_W),n.get('h',BOX_H); c=TYPE_COLORS.get(n.get('type','Unknown'),TYPE_COLORS['Unknown']); lab=n.get('label',n['id']).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;'); parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" stroke="black"/>')
   lines=lab.split('\n')
   for j,line in enumerate(lines): yy=y+h/2+(j-(len(lines)-1)/2)*13+4; parts.append(f'<text x="{x+w/2}" y="{yy}" text-anchor="middle" font-family="Arial" font-size="12" font-weight="bold">{line}</text>')
  parts.append('</svg>'); return '\n'.join(parts)
if __name__=='__main__': HarrisApp().mainloop()
