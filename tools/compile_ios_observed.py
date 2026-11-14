"""Compile an explicitly observed diagnostic shader set from preserved matched Mac MSL.
No full-build stamp is emitted. Sources and reflection are retained byte-for-byte
apart from the target compiler identity. Side variants use the chain's own helpers.
"""
import argparse, concurrent.futures, json, os, re, sys, threading
from pathlib import Path

ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--repo',required=True,type=Path)
ap.add_argument('--mac-library',required=True,type=Path)
ap.add_argument('--trace',required=True,type=Path)
ap.add_argument('--output',required=True,type=Path)
ap.add_argument('--cache',required=True,type=Path)
ap.add_argument('--jobs',type=int,default=8)
a=ap.parse_args()
repo=a.repo.resolve()
sys.path[:0]=[str(repo/'dm/gfx/tools'),str(repo/'dm/ios/tools'),str(repo/'dm/tools')]
import shader_lib, shader_cache, dmsh_mtlcache, ios_metal, dmsh_vin, dmsh_pull, dmsh_side, dmsh_fetch, dmsh_chain, tool_lock
bad=tool_lock.check_tools()
if bad:raise RuntimeError('\n'.join(bad))
chain=dmsh_chain.version()
mac=shader_lib.view(a.mac_library)
keys=sorted(set(re.findall(r'\b[0-9a-f]{16}(?=_b\b)',a.trace.read_text())))
if not keys:raise RuntimeError('Trace names no shader keys')
a.output.mkdir(parents=True,exist_ok=False)
work=a.output/'work';work.mkdir()
out=a.output/('b-'+chain);out.mkdir()
store=shader_cache.Store(str(a.cache))
cache=dmsh_mtlcache.Cache(store,{'ios':('iphoneos',ios_metal.RECORD,ios_metal.compile)},str(work))
lock=threading.Lock();done=0

def shader(k):
 global done
 j=json.loads((mac/(k+'_b.json')).read_text())
 if j['chain']!=chain:raise RuntimeError('Mismatched source chain: '+k)
 full=(mac/(k+'_b.metal')).read_text()
 src=work/(k+'.metal');src.write_text(full)
 def comp(text,suffix):
  f=work/(k+suffix+'.metal');f.write_text(text)
  cache.compile('ios',str(f),str(out/(k+suffix+'.metallib')))
  f.unlink()
 if j['stage']=='ps':
  unit,info=dmsh_side.unit(full)
  side=set(info['alpha']+info['logic']) if unit else set()
  if bool(j.get('alpha') or j.get('logic'))!=bool(side):raise RuntimeError('Side metadata mismatch: '+k)
  fetch=None
  if j.get('fetch'):
   folded,fetch=dmsh_fetch.fold(unit or full,j['bindings'],om_only_ok=True)
   if not folded or fetch!=j['fetch']:raise RuntimeError('Fetch metadata mismatch: '+k)
   unit=folded
  if unit:
   f=work/(k+'_unit.metal');f.write_text(unit)
   suffix=['_b']+(['_bx'] if side else [])+(['_bf'] if fetch else [])
   groups=([side] if side else [])+([{'main0_f'}] if fetch else [])
   cache.compile_split('ios',str(f),[str(out/(k+s+'.metallib')) for s in suffix],lambda lib:dmsh_side.cut(lib,*groups))
   f.unlink()
  else:cache.compile('ios',str(src),str(out/(k+'_b.metallib')))
 else:cache.compile('ios',str(src),str(out/(k+'_b.metallib')))
 if j.get('vin'):
  v,shadows=dmsh_vin.variant(full)
  if not v or shadows!=j['vin']['shadow']:raise RuntimeError('Vertex shadow metadata mismatch: '+k)
  comp(v,'_bv')
 if j.get('pull'):
  v,info=dmsh_pull.variant(full)
  if not v or {x:y for x,y in info.items() if y is not None}!=j['pull']:raise RuntimeError('Pull metadata mismatch: '+k)
  comp(v,'_bp')
 (out/(k+'_b.json')).write_text(json.dumps(cache.with_compiler('ios',j),indent=1)+'\n')
 src.unlink()
 with lock:
  done+=1
  if done%10==0 or done==len(keys):print(f'Compiled {done}/{len(keys)} observed shaders',flush=True)
 return k

print(f'Compiling {len(keys)} observed keys for iOS, chain {chain}',flush=True)
with concurrent.futures.ThreadPoolExecutor(a.jobs) as pool:results=list(pool.map(shader,keys))
report={'chain':chain,'diagnostic_partial':True,'source_library':str(a.mac_library),'trace':str(a.trace),'keys':keys,'compiled':len(results),'compiler_record':ios_metal.RECORD}
(a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
shader_lib.write({p.name:str(p) for p in out.iterdir()},str(out)+'.img')
print(cache.summary(),flush=True)
print(f'Complete: {out}.img (partial diagnostic, no full-build stamp)',flush=True)
