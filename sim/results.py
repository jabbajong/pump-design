import glob,sys
base=sys.argv[1] if len(sys.argv)>1 else '0'
def load(name,fn,col):
    out={}
    for f in sorted(glob.glob(f'postProcessing/{name}/*/{fn}*.dat'),key=lambda f:float(f.split('/')[-2])):
        for l in open(f):
            if l[0]!='#' and len(l.split())>col:
                r=l.split(); out[float(r[0])]=float(r[col])
    return out
o,i,m=load('outH','surfaceFieldValue',1),load('inH','surfaceFieldValue',1),load('torque','moment',3)
T=sorted(set(o)&set(i)&set(m))
def stats(sel):
    n=len(sel); h=[(o[t]-i[t])/9.81 for t in sel]; H=sum(h)/n; M=-sum(m[t] for t in sel)/n
    return H,min(h),max(h),M,(1000*9.81*0.02*H/(M*154.462) if M else 0)
steps=int(sys.argv[2]) if len(sys.argv)>2 else 100
for k in range(steps,len(T)+1,steps):
    H,lo,hi,M,e=stats(T[k-steps:k])
    print('t=%.5g H=%.1f m (%.1f..%.1f) torque=%.1f Nm shaft=%.2f kW eff=%.3f'%(T[k-1],H,lo,hi,M,M*154.462/1000,e))
