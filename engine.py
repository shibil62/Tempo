import math, json, subprocess, shutil, threading, tempfile, os
from pathlib import Path

from timeline import spans, duration
FLAGS=getattr(subprocess,"CREATE_NO_WINDOW",0)
D=Path(__file__).resolve().parent
def binary(n):
    p=D/(n+'.exe')
    return str(p) if p.exists() else shutil.which(n)

def probe(path):
    cmd=[binary('ffprobe'),'-v','error','-protocol_whitelist','file,pipe','-show_streams','-show_format','-of','json',str(path)]
    p=subprocess.run(cmd,capture_output=True,creationflags=FLAGS)
    if p.returncode: raise ValueError(p.stderr.decode(errors='replace')[-600:])
    m=json.loads(p.stdout)
    v=next((s for s in m['streams'] if s['codec_type']=='video' and not s['disposition']['attached_pic']),None)
    if not v: raise ValueError('No video track.')
    dur=float(v.get('duration',m['format'].get('duration',0)))
    if not math.isfinite(dur) or dur<.05: raise ValueError('Cannot read clip length.')
    return dur,v['index'],any(s['codec_type']=='audio' for s in m['streams'])

def plan(left,right,a,b,rates):
    # Each interval uses source seconds. Integrate reciprocal speed analytically.
    expr='T'
    chunks=[]
    def add(x,y,t):
        if y-x>1e-8: chunks.append((x-left,y-left,t))
    add(left,min(a,right),min(a,right)-left)
    w=(b-a)/4
    for i,(r,s) in enumerate(zip(rates,rates[1:])):
        base=a+i*w
        x,y=max(left,base),min(right,base+w)
        if y<=x: continue
        k=(s-r)/w
        r+=k*(x-base)
        h=y-x
        u=f'clip(T-{x-left:.10f},0,{h:.10f})'
        if abs(k)<1e-8:
            expr+=f'+{u}*(1/{r:.12f}-1)'
            add(x,y,h/r)
        else:
            expr+=f'+log(1+({k:.14f})*{u}/{r:.12f})/({k:.14f})-{u}'
            n=min(12,max(1,int(h/.16)))
            for j in range(n):
                p,q=h*j/n,h*(j+1)/n
                add(x+p,x+q,math.log((r+k*q)/(r+k*p))/k)
    add(max(left,b),right,right-max(left,b))
    return expr,chunks,sum(t for _,_,t in chunks)

def run(args,stop,progress):
    if stop.is_set(): raise InterruptedError()
    with tempfile.TemporaryFile() as log:
        proc=subprocess.Popen([binary('ffmpeg'),'-nostdin','-v','error','-progress','pipe:1','-y']+args,creationflags=FLAGS,stdout=subprocess.PIPE,stderr=log,text=True)
        def watch():
            while proc.poll() is None:
                if stop.wait(.2):
                    if proc.poll() is None: proc.kill()
                    return
        threading.Thread(target=watch,daemon=True).start()
        for line in proc.stdout:
            if line.startswith('out_time_us=') and line.strip().split('=')[1].isdigit():
                progress(int(line.split('=')[1])/1e6)
        proc.stdout.close()
        proc.wait()
        if stop.is_set(): raise InterruptedError()
        if proc.returncode:
            log.seek(0)
            raise RuntimeError(log.read().decode(errors='replace')[-1000:] or 'Encoder stopped. Try a smaller export size.')

def audio_graph(chunks,total):
    filters=[]
    for i,(x,y,t) in enumerate(chunks):
        rate=(y-x)/t
        chain=[]
        while rate<.5: chain.append('atempo=0.5');rate*=2
        while rate>2: chain.append('atempo=2');rate/=2
        if abs(rate-1)>1e-6: chain.append(f'atempo={rate}')
        chain+=['apad',f'atrim=duration={t:.9f}']
        filters.append(f'[0:a:0]atrim=start={x:.9f}:end={y:.9f},asetpts=PTS-STARTPTS,'+','.join(chain)+f'[a{i}]')
    labels=''.join(f'[a{i}]' for i in range(len(chunks)))
    filters.append(labels+f'concat=n={len(chunks)}:v=0:a=1,aresample=48000,apad,atrim=duration={total:.9f}[a]')
    return filters

def export(src,dest,ranges,a,b,rates,size,fps,smooth,sound,report,stop):
    src,dest=Path(src),Path(dest)
    if src.resolve()==dest.resolve() or (dest.exists() and src.samefile(dest)): raise ValueError('Choose a different output file.')
    dur,idx,audio=probe(src)
    audio=audio and sound
    if not ranges or not 0<=a<b<=duration(ranges)+.001 or len(rates)!=5 or not all(.125<=r<=8 for r in rates): raise ValueError('Invalid range or speed.')
    plans=[plan(x,y,a,b,rates) for x,y,l,r in spans(ranges)]
    total=sum(p[2] for p in plans)
    scale=f"scale='trunc(iw*min(1,{size}/min(iw,ih))/2)*2':'trunc(ih*min(1,{size}/min(iw,ih))/2)*2'" if size else 'pad=ceil(iw/2)*2:ceil(ih/2)*2'
    motion=f'minterpolate=fps={fps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:me=epzs' if smooth else f'fps={fps}'
    with tempfile.TemporaryDirectory(dir=dest.parent,prefix='Tempo-') as tmp:
        folder=Path(tmp)
        done=0
        frames=0
        files=[]
        for j,((l,r),(expr,chunks,t)) in enumerate(zip(ranges,plans)):
            count=max(1,round((done+t)*fps)-frames)
            frames+=count
            vf=f"[0:{idx}]{scale},format=yuv420p,setpts=PTS-STARTPTS,settb=AVTB,tpad=stop_mode=clone:stop=4,setpts='if(eq(N,0),0,max(PTS,PREV_OUTPTS+1000))',setpts='({expr})/TB',{motion},tpad=stop_mode=clone:stop_duration=1,trim=end_frame={count},setpts=N/({fps}*TB)[v]"
            graph=[vf]+(audio_graph(chunks,count/fps) if audio else [])
            script=folder/'graph.txt'
            script.write_text(';'.join(graph),encoding='ascii')
            part=folder/f'part{j}.mov'
            files.append(f"file '{part.name}'")
            cmd=['-protocol_whitelist','file,pipe','-ss',f'{l:.9f}','-t',f'{r-l:.9f}','-threads','2','-i',str(src),'-filter_complex_threads','2','-filter_complex_script',str(script),'-map','[v]']
            if audio: cmd+=['-map','[a]','-c:a','pcm_s16le','-ac','2']
            cmd+=['-c:v','libx264','-threads','2','-preset','veryfast','-crf','17','-r',str(fps),str(part)]
            run(cmd,stop,lambda sec:report(min(97,97*(done+min(t,sec))/total)))
            done+=t
        listing=folder/'parts.txt'
        listing.write_text('\n'.join(files)+'\n',encoding='ascii')
        result=folder/'result.mp4'
        run(['-f','concat','-safe','1','-i',str(listing),'-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',str(result)],stop,lambda sec:report(min(99,97+2*sec/total)))
        length,_,_=probe(result)
        if abs(length-frames/fps)>max(.05,1.1/fps): raise ValueError('Output length mismatch. Move the cut away from the final frame.')
        if stop.is_set(): raise InterruptedError()
        os.replace(result,dest)
