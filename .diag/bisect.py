import subprocess
r = subprocess.run(['alchem', 'test', 'disk_store'], capture_output=True, text=True)
out = (r.stdout + r.stderr).splitlines()
i = next((n for n, l in enumerate(out) if '1) test' in l), 0)
for l in out[i:i + 25]: print('ds|', l, flush=True)
