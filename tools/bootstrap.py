#!/usr/bin/env python3
"""Reconstruct the pinned source checkout without modifying an existing checkout."""
import argparse,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def run(*args,cwd=None):subprocess.run(args,cwd=cwd,check=True)
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--source',help='Optional existing upstream checkout for offline verification');ap.add_argument('--destination',type=Path,default=ROOT/'work/nxnative');a=ap.parse_args()
 info=json.loads((ROOT/'UPSTREAM.json').read_text());dest=a.destination.resolve()
 if dest.exists():raise SystemExit(f'Refusing existing destination: {dest}')
 dest.mkdir(parents=True);run('git','init',str(dest));run('git','remote','add','origin',info['url'],cwd=dest)
 run('git','fetch','--depth=1',a.source or info['url'],info['commit'],cwd=dest)
 run('git','checkout','--detach','FETCH_HEAD',cwd=dest)
 run('git','apply','--check',str(ROOT/'patches/current.patch'),cwd=dest)
 run('git','apply',str(ROOT/'patches/current.patch'),cwd=dest)
 run('git','diff','--check',cwd=dest)
 print(f'Reconstructed source: {dest}\nSource changes are intentionally uncommitted. See HANDOFF.md before testing.')
if __name__=='__main__':main()
