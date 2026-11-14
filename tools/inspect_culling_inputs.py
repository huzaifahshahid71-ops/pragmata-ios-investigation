import json,struct,sys
from pathlib import Path
from flight_marks import completion_set
p=Path(sys.argv[1]);j=json.loads(p.read_text());b=(p.parent/j['bin']).read_bytes();ro,_=j['sections']['records'];mo,_=j['sections']['marks'];so,_=j['sections']['snap']
marks=[struct.unpack_from('<2Q',b,mo+i*16) for i in range(j['marks_n'])];done=completion_set(marks,j['marks_mode']);ps=[]
for line in (p.parent/'pools.tsv').read_text().splitlines():
 a=line.split('\t')
 if len(a)==6 and a[0]=='pool':ps.append(tuple(int(v,0) for v in a[1:]))
def own(a,gpu=False):
 return [dict(lo=hex(x[0]),hi=hex(x[1]),gpu=hex(x[2]),resident=x[4]) for x in ps if (x[2]<=a<x[3] if gpu else x[0]<=a<x[1])]
rows=[]
for i in range(j['rec_n']):
 r=b[ro+1024*i:ro+1024*(i+1)];s,f=struct.unpack_from('<2Q',r)
 if r[56:72].rstrip(b'\0')!=b'12a52b683eec95c1' or marks[s&(j['marks_n']-1)][0]!=s or s in done:continue
 si=struct.unpack_from('<I',r,120)[0];sn=b[so+(si-1)*1024:so+si*1024] if si else b''
 good=bool(sn) and struct.unpack_from('<Q',sn,32)[0]==s
 bs=[]
 for k in range(min(r[53],20)):
  kd,fl,aid,how,reg,rw,slot,words,size,off,guest,gpu,blen,pad=struct.unpack_from('<8B2I2QII',r,128+40*k)
  ent=dict(aid=aid,kind=chr(kd),guest=hex(guest),gpu=hex(gpu),owners=own(gpu,True))
  if good and slot:
   d=sn[64+(slot-1)*240:64+(slot-1)*240+words*4]
   ent['constants_hex']=d.hex();ent['pointers']=[]
   for at in range(0,len(d)-7,4):
    a=struct.unpack_from('<Q',d,at)[0]
    if 0x7000000000<=a<0x9000000000:ent['pointers'].append(dict(offset=at,value=hex(a),owners=own(a)))
  bs.append(ent)
 rows.append(dict(seq=s,fence=f,snapshot_valid=good,bindings=bs))
print(json.dumps(rows,indent=2))
