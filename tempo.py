from pathlib import Path
import os
base=Path(__file__).resolve().parent
if (base/'tcl').exists():
    for name in ['tcl','tk']:
        os.environ[name.upper()+'_LIBRARY']=str(base/'tcl'/(name+'8.6'))
import tkinter as tk
from timeline import *
from tkinter import ttk, filedialog, messagebox
from engine import *
import queue,time

BG='#121315'; PANEL='#1c1d20'; TEXT='#f4f4f5'; MUTED='#b2b4bc'; GREEN='#b9cfef'; DARK='#0e0f11'
W,H=448,252
def button(p,text,fn,bright=False):
    icon=base/'icons'/(text.split()[0]+'.png')
    image=tk.PhotoImage(file=str(icon)) if icon.is_file() else None
    w=tk.Button(p,text=('  ' if image else '')+text,command=fn,relief='flat',bg=GREEN if bright else '#2c2d31',
                fg=DARK if bright else TEXT,activebackground='#45484e',activeforeground=TEXT,
                disabledforeground='#74777d',bd=0,highlightthickness=0,padx=10,pady=6,cursor='hand2',compound='left',image=image or '')
    w.icon=image
    return w

def row(p):
    f=tk.Frame(p,bg=p['bg']);f.pack(fill='x',pady=4);return f

def label(p,text,color=MUTED):
    return tk.Label(p,text=text,bg=p['bg'],fg=color)

class App:
    def __init__(self,root):
        self.root=root
        root.bind_class("Button","<ButtonPress-1>",self.leave_field,add="+")
        root.title('Tempo   •   Video speed editor')
        if os.name=='nt':root.iconbitmap(str(base/'Tempo.ico'))
        self.future=[];self.before=None;self.icons={}
        root.bind('<Control-z>',lambda e:self.undo())
        root.bind('<Control-y>',lambda e:self.undo(True))
        root.bind('<Control-Shift-Z>',lambda e:self.undo(True))
        root.bind('<space>',lambda e:self.play() if not isinstance(e.widget,tk.Entry) else None)
        root.bind('<Delete>',lambda e:self.cut(False) if not isinstance(e.widget,tk.Entry) else None)
        root.bind('<Left>',lambda e:self.step(-1) if not isinstance(e.widget,tk.Entry) else None)
        root.bind('<Right>',lambda e:self.step(1) if not isinstance(e.widget,tk.Entry) else None)
        root.tk.call('tk','scaling',1.30)
        root.configure(bg=BG,padx=16,pady=8)
        root.option_add('*Font','{Segoe UI} 10')
        root.resizable(False,False)
        self.src=None; self.busy=False; self.player=None; self.pending=None
        self.ranges=[];self.history=[];self.d=8.;self.a=2.;self.b=6.;self.pos=0.
        self.rates=[1.]*5;self.events=queue.SimpleQueue();self.drag=None
        top=row(root)
        tk.Label(top,text='◢  Tempo',bg=BG,fg=GREEN,font=('Segoe UI',17,'bold')).pack(side='left')
        self.name=label(top,'Open a video to begin');self.name.pack(side='left',padx=18)
        self.undoBtn=button(top,'Undo',self.undo)
        self.redoBtn=button(top,'Redo',lambda:self.undo(True))
        for btn in (self.redoBtn,self.undoBtn):btn.pack(side='right',padx=3)
        button(top,'Open video',self.open,True).pack(side='right')
        body=row(root)
        L=tk.Frame(body,bg=PANEL,padx=12,pady=9);L.pack(side='left',fill='y')
        R=tk.Frame(body,bg=PANEL,padx=12,pady=9);R.pack(side='right',padx=(10,0),fill='y')
        self.screen=tk.Canvas(L,width=W,height=H,bg='#060709',highlightthickness=0);self.screen.pack()
        self.screen.create_text(W/2,H/2-12,text='Open a video',fill=TEXT,font=('Segoe UI',16,'bold'),tags='empty')
        self.screen.create_text(W/2,H/2+19,text='MP4    MOV    MKV    WEBM',fill=MUTED,tags='empty')
        self.screen.bind('<Button-1>',lambda e:None if self.busy else (self.play() if self.src else self.open()))
        self.image=self.screen.create_image(0,0,anchor='nw')
        z=row(L)
        self.playbtn=button(z,'Play',self.play);self.playbtn.pack(side='left')
        self.clock=label(z,'0.00 s',TEXT);self.clock.pack(side='left',padx=10)
        for text,cmd in [('End here',lambda:self.setpoint(1,self.pos)),('Start here',lambda:self.setpoint(0,self.pos))]:
            button(z,text,cmd).pack(side='right',padx=2)
        self.rail=tk.Canvas(L,width=W,height=48,bg=DARK,highlightthickness=0,cursor='crosshair');self.rail.pack()
        self.rail.bind('<Button-1>',self.seek);self.rail.bind('<B1-Motion>',self.seek)
        self.rail.bind('<ButtonRelease-1>',self.finish)
        z=row(L);self.fields=[]
        for i,title in enumerate(['Start (s)','End (s)']):
            label(z,title).pack(side='left')
            ent=tk.Entry(z,highlightthickness=0,width=8,relief='flat',bg=DARK,fg=TEXT,insertbackground=TEXT)
            ent.pack(side='left',padx=6,ipady=4);self.fields.append(ent)
            ent.bind('<Return>',lambda e:self.apply())
            ent.bind('<FocusOut>',lambda e:self.apply() if not self.busy else None)
        
        button(z,'Select all',self.all).pack(side='right')
        z=row(L)
        for text,cmd in [('Delete range',lambda:self.cut(False)),('Trim to range',lambda:self.cut(True))]:
            button(z,text,cmd).pack(side='left',padx=3)
        z=row(R)
        label(z,'Speed curve',TEXT).pack(side='left')
        label(z,'Selected range').pack(side='right')
        self.graph=tk.Canvas(R,width=362,height=196,bg=DARK,highlightthickness=0,cursor='sb_v_double_arrow');self.graph.pack(pady=6)
        self.graph.bind('<Button-1>',self.point);self.graph.bind('<B1-Motion>',self.point);self.graph.bind('<ButtonRelease-1>',self.finish)
        label(R,'Drag dots vertically or choose a preset.').pack(anchor='w')
        z=row(R)
        for text,r in [('0.25×',.25),('0.5×',.5),('1×',1),('2×',2),('Dip',[1,.5,.25,.5,1])]:
            button(z,text,lambda r=r:self.preset(r)).pack(side='left',padx=2)
        z=row(R);label(z,'Uniform speed').pack(side='left')
        self.speed=label(z,'1×',GREEN);self.speed.pack(side='right')
        self.slider=tk.Scale(R,from_=-3,to=3,resolution=.01,orient='horizontal',showvalue=False,
                        bg=PANEL,troughcolor=DARK,activebackground=GREEN,highlightthickness=0,bd=0)
        self.slider.pack(fill='x')
        self.slider.bind('<Button-1>',lambda e:self.begin())
        self.slider.bind('<ButtonRelease-1>',lambda e:(self.slide(),self.finish()))
        self.slider.bind('<B1-Motion>',lambda e:self.root.after_idle(self.slide))
        self.slider.bind('<KeyRelease>',lambda e:self.slide())
        z=row(R)
        for s in ['0.125×','1×','8×']:label(z,s).pack(side='left',expand=True)
        self.info=label(R,'',GREEN);self.info.pack(anchor='w',pady=6)
        label(R,'Preview    448 × 252    /    10 fps    /    Muted').pack(anchor='w')
        label(R,'Smooth frames are generated on export.').pack(anchor='w')
        z=row(root)
        self.size=tk.StringVar(value='720p');self.fps=tk.StringVar(value='60')
        self.smooth=tk.BooleanVar(value=True);self.sound=tk.BooleanVar(value=True)
        button(z,'Settings',self.settings).pack(side='left')
        self.summary=label(z,'720p    /    60 fps    /    Smooth    /    Audio on');self.summary.pack(side='left',padx=12)
        self.go=button(z,'Export MP4',self.save,True);self.go.pack(side='right')
        style=ttk.Style(root);style.theme_use('clam');style.configure('Horizontal.TProgressbar',troughcolor=BG,background=GREEN,borderwidth=0,lightcolor=GREEN,darkcolor=GREEN,thickness=3);self.bar=ttk.Progressbar(root);self.bar.pack(fill='x',pady=3)
        self.status=label(root,'Drag the handles to select a range. Delete removes it. Trim keeps only that range.')
        self.status.pack(anchor='w')
        self.update();self.poll();root.protocol('WM_DELETE_WINDOW',self.close)

    def leave_field(self,event):
        if isinstance(self.root.focus_get(),tk.Entry) and not self.busy:
            self.root.focus_set()
    def note(self,s):self.status.configure(text=s[:100])
    def open(self):
        path=filedialog.askopenfilename(filetypes=[('Video','*.mp4 *.mov *.mkv *.webm *.avi *.m4v'),('All','*')])
        if path:self.load(path)
    def load(self,path):
        self.halt()
        try:self.d,self.idx,_=probe(path)
        except Exception as e:return messagebox.showerror('Cannot open clip',str(e))
        self.screen.delete('empty');self.screen.itemconfigure(self.image,image='');self.future=[];self.before=None;self.src=Path(path);self.name.configure(text=self.src.name[:42])
        self.ranges=[(0,self.d)];self.history=[];self.a=0.;self.b=self.d
        self.pos=0.;self.rates=[1.]*5;self.slider.set(0);self.update();self.preview(0)
        self.note('Drag the handles or type seconds. Delete removes the range. Trim keeps only that range.')
    def halt(self):
        if self.pending:self.root.after_cancel(self.pending);self.pending=None
        if self.player:
            self.player.set();self.player=None
        self.playbtn.configure(text='  Play',image=self.playbtn.icon)
    def preview(self,t,play=False):
        if not self.src or self.busy:return
        self.halt()
        self.pos=t;self.timeline()
        cancel=threading.Event();self.player=cancel
        path=str(self.src);idx=self.idx;d=self.d
        if self.busy:return
        a,b,rates=self.a,self.b,self.rates.copy()
        if play:
            sections=[(l+max(0,t-u),r,max(t,u),v) for u,v,l,r in spans(self.ranges) if v>t]
        else:
            l,r=locate(self.ranges,t)
            sections=[(l,r,t,t)]
        def worker():
            try:
                for x,y,u,v in sections:
                    if cancel.is_set():break
                    if play:
                        expr,_,length=plan(u,v,a,b,rates)
                        timing=f"settb=AVTB,setpts='({expr})/TB',fps=10,"
                    else:timing='';length=.1
                    cmd=[binary('ffmpeg'),'-nostdin','-v','error','-protocol_whitelist','file,pipe','-ss',str(x),'-t',str(max(.001,y-x)),'-threads','1','-i',path,'-map',f'0:{idx}','-an','-filter_threads','1','-vf',timing+f'scale={W}:{H}:force_original_aspect_ratio=decrease:flags=fast_bilinear,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,setsar=1','-frames:v',str(max(1,math.ceil(length*10)) if play else 1),'-pix_fmt','rgb24','-f','rawvideo','pipe:1']
                    with subprocess.Popen(cmd,creationflags=FLAGS,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL) as p:
                        n=0
                        try:
                            while not cancel.is_set():
                                data=p.stdout.read(W*H*3)
                                if len(data)!=W*H*3:break
                                if not n:start=time.monotonic()
                                if cancel.wait(max(0,start+n/10-time.monotonic())):break
                                pt=t
                                if play:
                                    low,high=u,v
                                    for _ in range(13):
                                        mid=(low+high)/2
                                        if plan(u,mid,a,b,rates)[2]<n/10:low=mid
                                        else:high=mid
                                    pt=low
                                if self.events.qsize()<3:self.events.put(('frame',cancel,pt,data))
                                n+=1
                        finally:
                            if p.poll() is None:p.kill()
                    if not n and not cancel.is_set():self.events.put(('notice',cancel,'Preview unavailable here. Seek earlier or try another clip.'))
            except Exception as e:self.events.put(('notice',cancel,str(e)))
            finally:self.events.put(('end',cancel))
        if play:self.playbtn.configure(text='Pause',image='')
        self.pending=self.root.after(15 if play else 90,lambda:self.launch(worker))
    def launch(self,worker):
        self.pending=None;threading.Thread(target=worker,daemon=True).start()
    def play(self):
        if not self.src or self.busy:return
        if not self.apply():return
        if 'Pause' in self.playbtn['text']:self.halt()
        else:self.preview(self.pos if self.pos<self.d-.11 else 0.,True)
    def seek(self,e):
        if self.busy:return
        t=min(self.d,max(0,(e.x-8)*self.d/(W-16)))
        if self.drag is None:
            self.begin()
            self.drag=min((0,1),key=lambda i:abs([self.a,self.b][i]-t))
            if abs([self.a,self.b][self.drag]-t)>self.d*.023:self.drag=2
        if self.drag==2:self.preview(t)
        else:self.setpoint(self.drag,t)
    def setpoint(self,i,t):
        if not self.src or self.busy:return
        old=self.snapshot()
        if i:self.b=min(self.d,max(t,self.a+.01))
        else:self.a=max(0,min(t,self.b-.01))
        self.record(old);self.update();self.preview(self.b if i else self.a)
    def apply(self):
        old=self.snapshot()
        try:
            a,b=[float(e.get()) for e in self.fields]
            if not 0<=a<min(b,self.d) or b>self.d+.00051:raise ValueError
            self.a,self.b=a,(self.d if b==round(self.d,3) else min(self.d,b));self.record(old);self.update();return True
        except ValueError:self.note('Enter a start and end inside the video.');return False
    def settings(self):
        win=tk.Toplevel(self.root);win.title('Export settings');win.configure(bg=PANEL,padx=24,pady=18)
        win.transient(self.root);win.resizable(False,False);win.grab_set()
        for name,var,values,hint in [
            ('Video size',self.size,['480p','720p','1080p','Original'],'720p is a good starting point. Larger videos take longer.'),
            ('Frames per second',self.fps,['24','30','60'],'60 gives smoother motion. Use 30 for quicker exports.')]:
            z=row(win);label(z,name,TEXT).pack(side='left')
            ttk.Combobox(z,textvariable=var,values=values,state='readonly',width=12).pack(side='right')
            label(win,hint).pack(anchor='w',pady=(0,12))
        for name,var,hint in [('Smooth motion',self.smooth,'Create intermediate frames. Turn off for a quick draft.'),('Include audio',self.sound,'Keep the first audio track and adjust its speed.')]:
            tk.Checkbutton(win,text=name,variable=var,bg=PANEL,fg=TEXT,selectcolor=DARK,activebackground=PANEL,activeforeground=GREEN).pack(anchor='w')
            label(win,hint).pack(anchor='w',pady=(0,12))
        def done():
            self.summary.configure(text='    /    '.join([self.size.get(),self.fps.get()+' fps','Smooth' if self.smooth.get() else 'Draft','Audio on' if self.sound.get() else 'Muted']))
            win.destroy()
        button(win,'Done',done,True).pack(anchor='e');win.protocol('WM_DELETE_WINDOW',done)
    def step(self,n):
        if self.src and not self.busy:self.preview(min(self.d,max(0,self.pos+n*.05)))
    def snapshot(self):
        return (tuple(self.ranges),self.a,self.b,tuple(self.rates),self.pos)
    def begin(self):
        if not self.busy:
            if isinstance(self.root.focus_get(),tk.Entry):self.apply()
            self.before=self.snapshot()
    def finish(self,e=None):
        old=self.before;self.before=None;self.drag=None
        if old:self.record(old);self.update()
    def record(self,old):
        if self.src and self.before is None and old[:-1]!=self.snapshot()[:-1]:
            self.history=(self.history+[old])[-100:];self.future.clear()
    def all(self):
        old=self.snapshot();self.a=0;self.b=self.d;self.record(old);self.update()
    def cut(self,keep):
        if self.busy or not self.src or not self.apply():return
        old=self.snapshot();out=cut_ranges(self.ranges,self.a,self.b,keep)
        if not out:return self.note('Select a smaller range. At least 0.05 seconds must remain.')
        if abs(duration(out)-self.d)<1e-7:return
        self.halt();self.ranges=out;self.d=duration(out)
        self.pos=0. if keep else min(self.a,self.d)
        self.a=0.;self.b=self.d
        if not keep:self.rates=[1.]*5;self.slider.set(0)
        self.record(old);self.update();self.screen.itemconfigure(self.image,image='');self.preview(self.pos)
        self.note('Timeline updated. Undo restores your previous edit.')
    def undo(self,redo=False):
        src,dst=(self.future,self.history) if redo else (self.history,self.future)
        if self.busy or not src:return
        self.halt();dst.append(self.snapshot())
        ranges,self.a,self.b,rates,self.pos=src.pop()
        self.ranges=list(ranges);self.d=duration(ranges);self.rates=list(rates)
        self.slider.set(math.log2(self.rates[2]));self.update();self.screen.itemconfigure(self.image,image='');self.preview(self.pos)
        self.note('Redid edit.' if redo else 'Undid edit.')
    def slide(self):self.preset(round(2**self.slider.get(),3))
    def preset(self,r):
        if self.busy:return
        old=self.snapshot()
        if self.player and 'Pause' in self.playbtn['text']:self.halt()
        self.rates=r.copy() if isinstance(r,list) else [r]*5
        self.slider.set(math.log2(self.rates[2]));self.record(old);self.update()
    def point(self,e):
        if self.busy:return
        if e.type==tk.EventType.ButtonPress:self.halt();self.begin();self.dot=min(4,max(0,round((e.x-39)/75)))
        self.rates[self.dot]=round(2**min(3,max(-3,(100-e.y)/24)),3);self.update()
    def timeline(self):
        c=self.rail;c.delete('all')
        def X(t):return 8+t*(W-16)/self.d
        c.create_rectangle(8,10,W-8,38,fill='#3a3d43',outline='')
        c.create_rectangle(X(self.a),10,X(self.b),38,fill='#44566e',outline=GREEN)
        for i in range(1,50):
            x=X(i*self.d/50)
            c.create_line(x,12,x,21 if i%5==0 else 16,fill='#8f9fb2')
        for _,end,_,_ in list(spans(self.ranges))[:-1]:
            c.create_line(X(end),11,X(end),38,fill=DARK,width=2)
        for t in [self.a,self.b]:
            x=X(t);c.create_rectangle(x-5,7,x+5,41,fill=GREEN,outline='')
            c.create_line(x,19,x,29,fill=DARK,width=2)
        x=X(self.pos);c.create_line(x,4,x,46,fill='white',width=2)
        c.create_polygon(x-5,1,x+5,1,x,8,fill='white')
        self.clock.configure(text=f'{self.pos:.2f} / {self.d:.2f} s')
    def update(self):
        self.undoBtn.configure(state='normal' if self.history else 'disabled')
        self.redoBtn.configure(state='normal' if self.future else 'disabled')
        self.timeline()
        for e,v in zip(self.fields,[self.a,self.b]):
            e.delete(0,'end');e.insert(0,str(round(v,3)))
        g=self.graph;g.delete('all')
        for i in range(-3,4):
            y=100-i*24;g.create_line(30,y,355,y,fill='#53606e' if not i else '#283039')
            g.create_text(16,y,text=f'{2**i:g}',fill=MUTED,font=('Segoe UI',8))
        pts=[]
        for j in range(121):
            i=min(3,j//30);u=j/30-i;r=self.rates[i]*(1-u)+self.rates[i+1]*u
            pts.extend([39+j*2.5,100-24*math.log2(r)])
        g.create_line(*pts,fill=GREEN,width=2)
        for i,r in enumerate(self.rates):
            x,y=pts[i*60:i*60+2];g.create_oval(x-6,y-6,x+6,y+6,fill=GREEN)
            g.create_text(x,y-15,text=f'{r:g}×',fill=TEXT,font=('Segoe UI',8))
        self.speed.configure(text=f'{self.rates[0]}×' if len(set(self.rates))==1 else 'Custom')
        length=sum(plan(l,r,self.a,self.b,self.rates)[2] for l,r,_,_ in spans(self.ranges))
        self.info.configure(text=f'Selected   {self.b-self.a:.2f} s      /      Export   {length:.2f} s')
    def save(self):
        if self.busy:
            self.stop.set();self.note('Cancelling…');return
        if not self.src or not self.apply():return self.note('Open a clip and check the selected times first.')
        self.halt()
        dest=filedialog.asksaveasfilename(initialdir=str(self.src.parent),initialfile=self.src.stem+' - Tempo.mp4',defaultextension='.mp4',filetypes=[('MP4','*.mp4')])
        if dest:
            if Path(dest).suffix.lower()!='.mp4':return self.note('Choose a filename ending in .mp4.')
            self.start(dest)
    def start(self,dest):
        self.busy=True;self.stop=threading.Event();self.bar['value']=0
        self.note('Rendering on CPU. You can cancel at any time.')
        self.go.configure(text='Cancel')
        self.saved=[]
        def freeze(w):
            if w==self.go:return
            if isinstance(w,(tk.Entry,tk.Button,tk.Scale,tk.Checkbutton,ttk.Combobox)):
                self.saved.append((w,w['state']));w.configure(state='disabled')
            for ch in w.winfo_children():freeze(ch)
        freeze(self.root)
        self.graph.configure(state='disabled');self.rail.configure(state='disabled')
        params=(self.src,dest,self.ranges.copy(),self.a,self.b,self.rates.copy(),int(self.size.get()[:-1]) if self.size.get()!='Original' else 0,int(self.fps.get()),self.smooth.get(),self.sound.get())
        def work():
            try:
                export(*params,lambda p:self.events.put(('progress',p)),self.stop)
                self.events.put(('done',dest))
            except InterruptedError:self.events.put(('cancelled',))
            except Exception as e:self.events.put(('failed',str(e)))
        threading.Thread(target=work,daemon=True).start()
    def poll(self):
        while not self.events.empty():
            ev=self.events.get();kind=ev[0]
            if kind in ('frame','notice','end'):
                if ev[1]!=self.player:continue
                if kind=='frame':
                    self.pos=ev[2];self.timeline()
                    self.photo=tk.PhotoImage(data=f'P6\n{W} {H}\n255\n'.encode()+ev[3],format='PPM')
                    self.screen.itemconfigure(self.image,image=self.photo)
                elif kind=='notice':self.note(ev[2])
                else:self.halt()
            elif kind=='progress':
                self.bar['value']=ev[1];self.note(f'Exporting   {ev[1]:.1f}%   •   CPU rendering')
            else:
                self.busy=False
                for w,state in self.saved:w.configure(state=state)
                self.graph.configure(state='normal');self.rail.configure(state='normal')
                self.go.configure(text='  Export MP4')
                if kind=='done':
                    self.bar['value']=100;self.note('Saved  '+str(ev[1]))
                else:
                    self.bar['value']=0;self.note('Cancelled' if kind=='cancelled' else 'Export failed')
                    if kind=='failed':messagebox.showerror('Export failed',ev[1])
                if getattr(self,'quitting',False):self.root.destroy();return
        self.root.after(25,self.poll)
    def close(self):
        self.halt()
        if self.busy:
            if messagebox.askyesno('Quit Tempo','Cancel export and quit?'):
                self.quitting=True;self.stop.set()
        else:self.root.destroy()

if __name__=='__main__':
    root=tk.Tk()
    if not binary('ffmpeg') or not binary('ffprobe'):
        messagebox.showerror('Missing FFmpeg','Install FFmpeg and FFprobe or place both programs beside tempo.py. See README.txt.')
        root.destroy()
    else:
        app=App(root)
        root.mainloop()
