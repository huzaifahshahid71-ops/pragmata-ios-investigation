#!/usr/bin/env python3
"""Package an unsigned, partial-library diagnostic from locally regenerated inputs."""
import argparse,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ['work','patched','romfs','ios-shaders','env-file','output']:p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--checkout',type=Path,default=ROOT/'work/nxnative');p.add_argument('--version',default='0.7');a=p.parse_args()
 for n in ['patched','romfs','ios_shaders','env_file']:
  if not getattr(a,n).exists():p.error('Missing local input: '+str(getattr(a,n)))
 e=dict(os.environ,GAME='0400C76024710000',DM_GAMES_DIR=str(ROOT/'profile'),W=str(a.work.resolve()),PATCHED=str(a.patched.resolve()),ROMFS=str(a.romfs.resolve()),MSL_IOS=str(a.ios_shaders.resolve()),DM_ENV_FILE=str(a.env_file.resolve()),DM_DIAGNOSTIC_PARTIAL='1',DM_COPY_ROMFS='NO',DM_DISPLAY_NAME='PRAGMATA Diagnostic',DM_APP_VERSION=a.version,DM_SHOW_FPS='1',DM_PSO_GPUS='none')
 a.output.resolve().parent.mkdir(parents=True,exist_ok=True)
 subprocess.run(['bash','dm/ios/tools/build_ipa.sh',str(a.output.resolve())],cwd=a.checkout.resolve(),env=e,check=True)
if __name__=='__main__':main()
