"""Tkinter desktop front end. Run with Python 3.10+."""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
from pathlib import Path
from editor import Database, VERSION, export_profile, load_profile, candidates, export_sql

class App:
    def __init__(self, root):
        self.root=root; self.db=None; self.order=[]; self.byid={}; self.saved=None; self.groups=[]
        root.title(f'VIDAA Channel Editor {VERSION}'); root.geometry('980x650'); root.minsize(720,450)
        top=ttk.Frame(root,padding=10); top.pack(fill='x')
        for label, fn in [('Open DB',self.open),('Save new DB',self.save),('Export CSV profile',self.profile),('Restore CSV',self.restore),('Export SQL',self.sql)]:
            ttk.Button(top,text=label,command=lambda f=fn:self.run(f)).pack(side='left',padx=3)
        bar=ttk.Frame(root,padding=(10,0)); bar.pack(fill='x')
        self.group=ttk.Combobox(bar,state='readonly',width=37); self.group.pack(side='left'); self.group.bind('<<ComboboxSelected>>',lambda e:self.run(self.switch))
        self.search=tk.StringVar(); ttk.Label(bar,text='Search:').pack(side='left',padx=(12,4)); ttk.Entry(bar,textvariable=self.search).pack(side='left',fill='x',expand=True)
        self.search.trace_add('write',lambda *_:self.refresh())
        self.compact=tk.BooleanVar(); ttk.Checkbutton(bar,text='Number from 1',variable=self.compact,command=self.refresh).pack(side='right',padx=8)
        body=ttk.Frame(root,padding=10); body.pack(fill='both',expand=True)
        self.tree=ttk.Treeview(body,columns=('position','number','name','access','hd','dvb'),show='headings',selectmode='browse')
        for k,label,width in [('position','Rank',65),('number','New no.',80),('name','Channel',300),('access','Access',95),('hd','HD',55),('dvb','ONID / TSID / SID',155)]:
            self.tree.heading(k,text=label); self.tree.column(k,width=width,stretch=k=='name')
        self.tree.pack(side='left',fill='both',expand=True)
        scroll=ttk.Scrollbar(body,orient='vertical',command=self.tree.yview); scroll.pack(side='left',fill='y'); self.tree.configure(yscrollcommand=scroll.set)
        controls=ttk.Frame(body,padding=(8,0)); controls.pack(side='right',fill='y')
        for label, fn in [('↑ Up',lambda:self.move(-1)),('↓ Down',lambda:self.move(1)),('Move to rank…',self.move_to),('Reset order',self.reset)]:
            ttk.Button(controls,text=label,command=lambda f=fn:self.run(f)).pack(fill='x',pady=3)
        self.status=tk.StringVar(value='Open a USB-exported servicelist.db. Original files stay unchanged.')
        ttk.Label(root,textvariable=self.status,padding=10,wraplength=900).pack(fill='x')
    def run(self,fn):
        try: fn()
        except Exception as e: messagebox.showerror('VIDAA Channel Editor',str(e),parent=self.root)
    def require(self):
        if not self.db or not self.order: raise ValueError('Open a supported database and select a channel list first.')
    def open(self):
        path=filedialog.askopenfilename(filetypes=[('SQLite database','*.db'),('All files','*')])
        if not path: return
        db=Database(path)
        if not db.groups: raise ValueError('No TV or radio channels found.')
        if self.dirty() and not messagebox.askyesno('Discard order?','Open another file and discard the current unsaved order?'): return
        self.db=db; self.groups=db.groups; self.saved=None
        self.group['values']=[f'{name} — {"TV" if media==1 else "Radio"} ({n})' for _,name,media,n in self.groups]
        self.group.current(0); self.load_group()
    def dirty(self):
        return bool(self.order) and (self.order != self.original or self.compact.get())
    def switch(self):
        if self.dirty() and not messagebox.askyesno('Discard order?','Changing list discards the current edit. Continue?'):
            self.group.current(self.index); return
        self.load_group()
    def load_group(self):
        self.index=self.group.current(); self.list_id,_,self.media,_=self.groups[self.index]
        channels=self.db.channels(self.list_id,self.media); self.byid={c.id:c for c in channels}; self.original=list(self.byid); self.order=self.original.copy(); self.compact.set(False); self.search.set(''); self.refresh()
    def refresh(self):
        selected=self.tree.selection(); children=self.tree.get_children()
        if children: self.tree.delete(*children)
        if not self.order: return
        slots=list(range(1,len(self.order)+1)) if self.compact.get() else sorted(c.number for c in self.byid.values())
        query=self.search.get().strip().casefold()
        for rank,(item,number) in enumerate(zip(self.order,slots),1):
            ch=self.byid[item]
            if query and query not in ch.name.casefold(): continue
            self.tree.insert('','end',iid=str(item),values=(rank,number,ch.name,'Free' if ch.encrypted==0 else 'Encrypted' if ch.encrypted==1 else str(ch.encrypted),'Yes' if ch.hd else 'No',' / '.join(str(v) for v in ch.identity())))
        if selected and self.tree.exists(selected[0]): self.tree.selection_set(selected[0]); self.tree.see(selected[0])
        self.status.set(f'{self.db.path.name} | schema {self.db.user_version}, data version {self.db.version} | {len(self.order)} channels | edits affect this list only')
    def selection(self):
        self.require(); sel=self.tree.selection()
        if not sel: raise ValueError('Select a channel first.')
        return self.order.index(int(sel[0]))
    def move(self,delta):
        i=self.selection(); j=max(0,min(len(self.order)-1,i+delta)); self.order.insert(j,self.order.pop(i)); self.refresh()
    def move_to(self):
        i=self.selection(); n=simpledialog.askinteger('Move channel','New rank (within full list):',minvalue=1,maxvalue=len(self.order),parent=self.root)
        if n is not None: self.order.insert(n-1,self.order.pop(i)); self.refresh()
    def reset(self):
        self.require(); self.order=self.original.copy(); self.compact.set(False); self.refresh()
    def save(self):
        self.require(); path=filedialog.asksaveasfilename(initialfile='servicelist_edited.db',defaultextension='.db',filetypes=[('SQLite database','*.db')])
        if not path: return
        count=self.db.save(path,self.list_id,self.media,self.order,self.compact.get()); self.saved=Path(path)
        messagebox.showinfo('Saved',f'{count} program numbers changed. Original untouched.\nTest USB import on your TV before relying on this file.')
    def profile(self):
        self.require(); path=filedialog.asksaveasfilename(defaultextension='.csv',initialfile='channel-order.csv')
        if path: export_profile(path,[self.byid[i] for i in self.order])
    def restore(self):
        self.require(); path=filedialog.askopenfilename(filetypes=[('CSV profile','*.csv')])
        if not path: return
        rows=load_profile(path); chosen=[]; missing=[]
        for row in rows:
            hits=candidates(row,[self.byid[i] for i in self.order if i not in chosen])
            if not hits: missing.append(row['name']); continue
            if len(hits)>1:
                text='\n'.join(f'{n}: current {c.number}, {c.name}, DVB {c.identity()}, access {c.encrypted}, HD {c.hd}' for n,c in enumerate(hits,1))
                n=simpledialog.askinteger('Ambiguous channel',f"{row['name']}: choose candidate, or Cancel to abort the whole restore.\n{text}",minvalue=1,maxvalue=len(hits),parent=self.root)
                if n is None: return
                chosen.append(hits[n-1].id)
            else: chosen.append(hits[0].id)
        if not chosen: raise ValueError('No profile channels matched.')
        detail=f'{len(chosen)} matched, {len(missing)} missing. Matched channels go to the front; others retain relative order.\nMissing: '+', '.join(missing)
        if messagebox.askyesno('Apply profile in memory?',detail):
            self.order=chosen+[i for i in self.order if i not in chosen]; self.compact.set(True); self.refresh()
    def sql(self):
        self.require()
        if not self.saved: raise ValueError('Save a new DB first. SQL export uses the last saved file.')
        path=filedialog.asksaveasfilename(defaultextension='.sql',initialfile='servicelist_edited.sql')
        if path: export_sql(self.saved,path)

if __name__=='__main__':
    root=tk.Tk(); App(root); root.mainloop()
