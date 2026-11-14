"""Compare culling-dispatch binding ranges in one explicitly selected flight."""
import json,struct,sys
from pathlib import Path
p=Path(sys.argv[1]);j=json.loads(p.read_text());b=(p.parent/j['bin']).read_bytes()
ro,rl=j['sections']['records'];mo,ml=j['sections']['marks'];po,pl=j['sections']['pools']
pools=[struct.unpack_from('<4Q',b,po+i) for i in range(0,pl,32)]
mask=j['marks_n']-1
from flight_marks import completion_set
marks=[struct.unpack_from('<2Q',b,mo+16*i) for i in range(j['marks_n'])]
completed=completion_set(marks,j['marks_mode'])
rows=[]
for i in range(j['rec_n']):
 r=b[ro+1024*i:ro+1024*(i+1)]
 seq,fen=struct.unpack_from('<2Q',r);key=r[56:72].rstrip(b'\0').decode(errors='replace')
 if not seq or key!='12a52b683eec95c1':continue
 start=struct.unpack_from('<Q',b,mo+16*(seq&mask))[0]==seq
 end=seq in completed
 bs=[]
 for k in range(min(r[53],20)):
  kd,fl,aid,how,reg,rw,snap,pad,size,off,guest,gpu,blen,pad2=struct.unpack_from('<8B2I2QII',r,128+40*k)
  owner=[(lo,hi,base,g) for lo,hi,base,g in pools if g<=gpu<g+hi-base]
  bs.append(dict(aid=aid,kind=chr(kd),how=chr(how) if how else '-',guest=hex(guest),gpu=hex(gpu),bytes_left=blen-off,owners=len(owner)))
 rows.append(dict(seq=seq,fence=fen,start=start,end=end,bindings=bs))
print(json.dumps(dict(capture=p.name,pool_snapshot_count=len(pools),culling=sorted(rows,key=lambda x:x['seq'])),indent=2))
