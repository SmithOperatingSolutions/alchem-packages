import subprocess, os
def first(r): return (r.stdout + r.stderr).strip().splitlines()[:1] or 'ok'
os.makedirs('.diag/p', exist_ok=True)
probe = b'''defmodule Probe do
  def main() do
    {:ok, a} = Agent.start(fn -> 1 end)
    IO.inspect(Agent.get(a, fn n -> n end))
  end
end
'''
open('.diag/p/lf.alc', 'wb').write(probe)
open('.diag/p/crlf.alc', 'wb').write(probe.replace(b'\n', b'\r\n'))
for f in ['lf', 'crlf']:
    for cmd in ['check', 'run']:
        print(f'{cmd} probe {f}:', first(subprocess.run(['alchem', cmd, f'.diag/p/{f}.alc'], capture_output=True, text=True)), flush=True)
raw = open('password/password.alc', 'rb').read()
print('password has CRLF:', b'\r\n' in raw, flush=True)
open('.diag/p/password_lf.alc', 'wb').write(raw.replace(b'\r\n', b'\n'))
print('check password LF:', first(subprocess.run(['alchem', 'check', '.diag/p/password_lf.alc'], capture_output=True, text=True)), flush=True)
raw = open('disk_store/disk_store.alc', 'rb').read()
open('.diag/p/disk_store_lf.alc', 'wb').write(raw.replace(b'\r\n', b'\n'))
print('check disk_store LF:', first(subprocess.run(['alchem', 'check', '.diag/p/disk_store_lf.alc'], capture_output=True, text=True)), flush=True)
