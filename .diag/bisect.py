import subprocess, os, re
def first(r): return (r.stdout + r.stderr).strip().splitlines()[:1] or 'ok'
os.makedirs('.diag/p', exist_ok=True)
src = open('password/password.alc').read()
lines = src.split('\n')
spans = []
for n, l in enumerate(lines):
    if re.match(r'  defp? \w', l):
        k = n + 1
        while lines[k] != '  end': k += 1
        spans.append((n, k))
def stub_except(keep):
    skip = set()
    for x, (a, b) in enumerate(spans):
        if lines[a].split('(')[0].split()[-1] not in keep: skip.update(range(a + 1, b))
    res = []
    for n, l in enumerate(lines):
        if n in skip:
            if n - 1 not in skip: res.append('    raise("stub")')
            continue
        res.append(l)
    return '\n'.join(res)
v = {
  'only_verify': stub_except({'verify'}),
  'inline_attrs': src.replace('scheme != @scheme', 'scheme != "pbkdf2-sha256"').replace('iterations > @most_iterations', 'iterations > 100000000'),
  'no_secure_compare': src.replace('Crypto.secure_compare(Crypto.pbkdf2(:sha256, password, salt, iterations, size), key)', 'salt == key'),
  'no_pbkdf2': src.replace('Crypto.secure_compare(Crypto.pbkdf2(:sha256, password, salt, iterations, size), key)', 'Crypto.secure_compare(password, key)'),
  'no_if': src.replace('if scheme != @scheme or not String.starts_with?(count, "i=") or iterations < 1 or iterations > @most_iterations or size < 1 or size > 1024 do', 'if false do'),
  'no_replace_prefix': src.replace('Integer.parse(String.replace_prefix(count, "i=", ""))', 'Integer.parse(count)'),
}
for k, t in v.items():
    open(f'.diag/p/{k}.alc', 'w').write(t)
    print(f'check {k}:', first(subprocess.run(['alchem', 'check', f'.diag/p/{k}.alc'], capture_output=True, text=True)), flush=True)
