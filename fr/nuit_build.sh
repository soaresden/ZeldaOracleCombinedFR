#!/bin/bash
# Compile une langue sous out/zoc-nuit.gbc et montre erreurs et place libre
cd "$(dirname "$0")/.."
OUT_NAME=zoc-nuit.gbc PYTHON=/c/msys64/usr/bin/python timeout 118 bash build.sh "$@" > out/build_nuit.log 2>&1
grep -n "rror\|ERREUR\|FIX_REF\|->" out/build_nuit.log | grep -v "ignored\|md5" | tail -12
python - <<'PY'
r=open('out/zoc-nuit.gbc','rb').read()
def k(b):
    d=r[b*0x4000:(b+1)*0x4000]; n=0
    while d[-1-n]==d[-1]: n+=1
    return n
print('libre :',' '.join('%x:%d'%(b,k(b)) for b in (0,0x100,2,0x102,4,0x104,8,0x108,0xb,0x10b,0x39,0x139)))
PY
