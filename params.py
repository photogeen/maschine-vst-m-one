from pathlib import Path as P
import re,json
fx=re.findall('"([^"]+)"',P('upstream/mone.cpp').read_text().split('kFxName[34] = {')[1].split('};')[0])
assert len(fx)==34
rows=[];defaults=[]
def add(key,name,lo=0,hi=100,default=0,opts=None):
 if opts:hi=len(opts)-1
 rows.append((key,name,lo,hi,opts or []));defaults.append((default-lo)/(hi-lo))
add('bank','BANK',0,2049);add('preset','PRESET',0,99);add('master','LEVEL dB',-24,6,-4)
add('random','RANDOM',opts=['Off','Roll']);add('fx','EFFECTS',default=1,opts=['Off','On'])
for k in ['FX AMT','CUTOFF','FILTER EG','ATTACK','DECAY','SUSTAIN','RELEASE','VIBRATO']:add(k.lower().replace(' ','_'),k,-50,50)
add('pitch','BEND',-8192,8191);add('mod','MOD',0,127);add('pedal','DAMPER',opts=['Off','On'])
add('route','ROUTING',opts=['Stored','Parallel','Serial'])
for i in '12':
 add('type'+i,'FX '+i+' TYPE',opts=['Stored']+fx[:33]);add('on'+i,'FX '+i,opts=['Stored','Off','On'])
add('pan','PAN',-100,100);add('pressure','PRESSURE',0,127);add('width','WIDTH',0,150,100)
for i in '12':
 for j in range(8):add('fx'+i+'p'+str(j+1),'PARAM '+str(j+1) if j<6 else ['MIX L','MIX R'][j-6],0,101)
assert len(rows)==40
if __name__=='__main__':
 q=json.dumps
 P('src/bank.rs').write_text('const N:usize=40;static SPECS:[Spec;N]=[\n'+''.join('Spec{key:%s,name:%s,lo:%s.,hi:%s.,options:&%s},\n'%(q(k),q(n),l,h,q(o)) for k,n,l,h,o in rows)+'];\nconst DEFAULTS:[f64;N]='+str(defaults)+';\n')
