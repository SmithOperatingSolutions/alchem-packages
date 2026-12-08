import re, subprocess, sys
src = open('disk_store/disk_store.alc').read()
i = src.index('  def open(path: string)'); j = src.index('\n  end\n', i) + 7
body = src[i:j]
def run(name, text):
    open('disk_store/disk_store.alc', 'w').write(text)
    r = subprocess.run(['alchem', 'check', 'disk_store/disk_store.alc'], capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip().splitlines()
    print(f'{name}: {"ok" if r.returncode == 0 and not out else out[:1]}', flush=True)
variants = {
  'original': body,
  'stubbed': '  def open(path: string): result[Store, string] do\n    raise("stub")\n  end\n',
  'no_expand': body.replace('full = Path.expand(path)', 'full = path'),
  'load_only': '  def open(path: string): result[Store, string] do\n    case load(path, path) do\n      error(reason) -> error(reason)\n      ok(held) ->\n        {:ok, agent} = Agent.start(fn -> held end)\n        ok(%Store{id: 1, path: path, held: agent})\n    end\n  end\n',
  'registry_only': '  def open(path: string): result[Store, string] do\n    r = registry()\n    raise("stub")\n  end\n',
  'start_only': '  def open(path: string): result[Store, string] do\n    {:ok, agent} = Agent.start(fn -> %Held{open: true, path: path, values: %{}, size: 0, live: 0} end)\n    ok(%Store{id: 1, path: path, held: agent})\n  end\n',
  'expand_only': '  def open(path: string): result[Store, string] do\n    full = Path.expand(path)\n    raise(full)\n  end\n',
}
for name, v in variants.items():
    run(name, src[:i] + v + src[j:])
# each function alone, others stubbed
lines = src.split('\n')
spans = []
for n, l in enumerate(lines):
    if re.match(r'  defp? \w', l):
        k = n + 1
        while lines[k] != '  end': k += 1
        spans.append((n, k))
def stubbed(keep):
    skip = set()
    for x, (a, b) in enumerate(spans):
        if x not in keep: skip.update(range(a + 1, b))
    res = []
    for n, l in enumerate(lines):
        if n in skip:
            if n - 1 not in skip: res.append('    raise("stub")')
            continue
        res.append(l)
    return '\n'.join(res)
run('all_stubbed', stubbed(set()))
for x, (a, b) in enumerate(spans):
    open('disk_store/disk_store.alc', 'w').write(stubbed({x}))
    r = subprocess.run(['alchem', 'check', 'disk_store/disk_store.alc'], capture_output=True, text=True)
    if r.returncode != 0 or (r.stdout + r.stderr).strip():
        print('alone fails:', lines[a].strip()[:70], (r.stdout + r.stderr).strip().splitlines()[:1], flush=True)
open('disk_store/disk_store.alc', 'w').write(src)
