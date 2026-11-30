import subprocess, sys, json, os
from multiprocessing.pool import ThreadPool
names = sys.argv[1:] or 'H C01 C02 C03 C04 C05 C06 C07 C08 C09 C10 C11 C12 C13 C14 C15 C16 C17 C18 C19 C20'.split()
def one(n):
    r = subprocess.run(['python', 'ch.py', n], capture_output=True, text=True, cwd=__import__('os').environ.get('NV_EDIT_DIR','.')+'/post')
    return n, r.returncode, (r.stdout + r.stderr)[-300:]
with ThreadPool(4) as p:
    for n, c, o in p.imap_unordered(one, names): print(n, c, o.strip()[-300:], flush=True)
print('done')
