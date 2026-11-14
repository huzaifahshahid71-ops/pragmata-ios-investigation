import sys, json, struct, glob, os
d = sys.argv[1]; fence = int(sys.argv[2]) if len(sys.argv) > 2 else None
candidates = [os.environ['FLIGHT_JSON']] if os.environ.get('FLIGHT_JSON') else glob.glob(d + '/*.json')
if not candidates: raise SystemExit('No flight-recorder JSON files in ' + d)
# t_ns is uptime, and is not comparable across phone reboots. Prefer the
# most recently modified capture's process, then order that process's dumps.
metadata = [(p, json.load(open(p))) for p in candidates]
latest = max(metadata, key=lambda item: os.stat(item[0]).st_mtime_ns)[1]
pid = latest.get('pid')
j = max((j for _, j in metadata if j.get('pid') == pid), key=lambda x: (x.get('t_ns', 0), x.get('dump', 0)))
print('Selected flight:', j['bin'])
b = open(os.path.join(d, j['bin']), 'rb').read()
ro, rl = j['sections']['records']; mo, ml = j['sections']['marks']; so, sl = j['sections']['snap']
N = j['rec_n']; recs = {}
for i in range(N):
    r = b[ro + i*1024: ro + (i+1)*1024]
    seq, fen, ind, t, pas, ibuf, frame, kind, nb, nt, flags = struct.unpack_from('<6QI4B', r, 0)
    if not seq: continue
    key = r[56:72].rstrip(b'\0').decode(); x, y, z = struct.unpack_from('<3I', r, 88); tg = struct.unpack_from('<4H', r, 100); cnt = struct.unpack_from('<3I', r, 108); snap, = struct.unpack_from('<I', r, 120)
    binds = []
    for k in range(min(nb, 20)):
        kd, fl, aid, how, reg, rw, snapi, pad, size, boff, guest, gpu, blen, pad2 = struct.unpack_from('<8B2I2QII', r, 128 + 40*k)
        binds.append((chr(kd) if kd else '?', chr(fl) if fl else '-', aid, chr(how) if how else '-', reg, rw, size, boff, guest, gpu, blen, snapi))
    recs[seq] = dict(seq=seq, fence=fen, ind=ind, frame=frame, kind=kind, key=key, grid=(x, y, z), tg=tg[:3], cnt=cnt, snap=snap, flags=flags, binds=binds, torn=struct.unpack_from('<Q', r, 1016)[0] != seq)
marks = [struct.unpack_from('<2Q', b, mo + 16*i) for i in range(j['marks_n'])]
mask = j['marks_n'] - 1
def started(s): return marks[s & mask][0] == s
from flight_marks import completion_set
completed = completion_set(marks, j['marks_mode'])
def ended(s): return s in completed
seqs = sorted(recs)
print('records', len(seqs), 'seq', seqs[0], '..', seqs[-1], 'fences', recs[seqs[0]]['fence'], '..', recs[seqs[-1]]['fence'], 'fence_done', j['fence_done'], 'committed', j['fence_committed'])
disp = [s for s in seqs if recs[s]['kind'] == 1]
last_end = max((s for s in disp if ended(s)), default=None); print('last dispatch with end mark', last_end, recs[last_end]['key'] if last_end else None, 'fence', recs[last_end]['fence'] if last_end else None)
nxt = [s for s in disp if last_end is None or s > last_end][:int(os.environ.get('NN', '6'))]
def show(s):
    r = recs[s]; print(f"#{s} fence {r['fence']} frame {r['frame']} {r['key']} grid {r['grid']} tg {r['tg']} ind {r['ind']:#x} cnt {r['cnt']} flags {r['flags']:#x} start {started(s)} end {ended(s)} snap {r['snap']}")
    for (kd, fl, aid, how, reg, rw, size, boff, guest, gpu, blen, snapi) in r['binds']: print(f"    {kd} flag {fl} aid {aid} how {how} reg {reg} rw {rw} guest {guest:#x} size {size:#x} -> gpu {gpu:#x} (buffer off {boff:#x} len {blen:#x})")
    if r['snap']:
        sn = b[so + (r['snap']-1)*1024: so + r['snap']*1024]; print('    snap head', sn[:48].hex())
for s in nxt: show(s)
if fence:
    fs = [s for s in disp if recs[s]['fence'] == fence]; print('fence', fence, 'dispatches', len(fs), 'ended', sum(ended(s) for s in fs), 'started', sum(started(s) for s in fs))
    import collections; print(collections.Counter(recs[s]['key'] for s in fs))
    ne = [s for s in fs if not ended(s)][:4]
    for s in ne: show(s)
if os.environ.get('TRACE'):
    lo = int(os.environ['TRACE'], 0) & ~0xfff; print('--- dispatches touching page', hex(lo))
    for s in disp:
        r = recs[s]
        hit = [x for x in r['binds'] if lo <= x[8] < lo + 0x1000]
        if hit or lo <= r['ind'] < lo + 0x1000:
            sn = b[so + (r['snap']-1)*1024: so + (r['snap']-1)*1024 + 24].hex() if r['snap'] else ''
            print(f"#{s} f{r['fence']} {r['key']} grid {r['grid']} ind {r['ind']:#x} end {ended(s)} snapcnt {sn} | " + ' '.join(f"{x[0]}{x[2]}:{'w' if x[5] else 'r'}:{x[8]:#x}" for x in r['binds']))
    # all indirect dispatches' raw counts in the failing fence
    print('--- indirect counts in fence', fence)
    for s in disp:
        r = recs[s]
        if r['fence'] == fence and r['flags'] & 1 and r['snap']:
            sn = b[so + (r['snap']-1)*1024: so + (r['snap']-1)*1024 + 12]; print(s, r['key'], hex(r['ind']), struct.unpack('<3I', sn), ended(s))
if os.environ.get('CB'):
    for s in [int(x) for x in os.environ['CB'].split(',')]:
        r = recs[s]; sn = b[so + (r['snap']-1)*1024: so + r['snap']*1024]
        print(f"#{s} {r['key']} head {sn[:64].hex()}")
        for k in range(4):
            c = sn[64 + 240*k: 64 + 240*(k+1)]
            if any(c): print(f"   cb{k}:", ' '.join(f"{w:08x}" for w in struct.unpack('<60I', c)))
