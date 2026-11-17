#!/usr/bin/env python3
"""Update this handoff's patch from the reconstructed checkout, without touching game files."""
import argparse,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--checkout',type=Path,default=ROOT/'work/nxnative');a=ap.parse_args();r=a.checkout.resolve()
 def get(*args):return subprocess.check_output(['git',*args],cwd=r,text=True)
 base=json.loads((ROOT/'UPSTREAM.json').read_text())['commit']
 # Local commits on top of the pinned base are allowed; the patch is everything from the base to the working tree (commits and uncommitted changes together)
 if subprocess.run(['git','merge-base','--is-ancestor',base,'HEAD'],cwd=r).returncode!=0:raise SystemExit('HEAD does not descend from the pinned base. Reconcile UPSTREAM.json deliberately before exporting.')
 subprocess.run(['git','diff','--check',base],cwd=r,check=True)
 text=get('diff','--binary',base)
 for n in get('ls-files','--others','--exclude-standard').splitlines():
  f=r/n
  if f.suffix not in {'.py','.m','.c','.h','.inc','.md','.tsv','.yml','.sh','.swift'}:raise SystemExit('Review untracked file before export: '+n)
  q=subprocess.run(['git','diff','--no-index','--','/dev/null',n],cwd=r,capture_output=True,text=True)
  if q.returncode!=1:raise SystemExit('Cannot export '+n)
  text+=q.stdout
 (ROOT/'patches/current.patch').write_text(text)
 print('Patch updated. Review it for private data/game bytes; update HANDOFF.md and CHANGELOG.md, then commit in the handoff repository.')
if __name__=='__main__':main()
