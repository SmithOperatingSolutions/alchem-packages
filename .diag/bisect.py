import subprocess
for d in ['deflate', 'disk_store', 'option_parser', 'password', 'version', 'websocket']:
    r = subprocess.run(['alchem', 'test', d], capture_output=True, text=True)
    lines = [l for l in (r.stdout + r.stderr).splitlines() if 'tests,' in l or 'test,' in l or 'E_COMPILE' in l or ') test' in l]
    print(f'test {d}:', lines[:4], flush=True)
