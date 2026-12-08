import subprocess, os, textwrap
os.makedirs('.diag/p', exist_ok=True)
progs = {
 'plain_agent': '''
defmodule Probe do
  def main() do
    {:ok, a} = Agent.start(fn -> 1 end)
    IO.inspect(Agent.get(a, fn n -> n end))
  end
end
''',
 'require_agent': '''
defmodule Probe do
  require "alchem" "v0.7.1"
  def main() do
    {:ok, a} = Agent.start(fn -> 1 end)
    IO.inspect(Agent.get(a, fn n -> n end))
  end
end
''',
 'diskstore_name': '''
defmodule DiskStore do
  def start(): integer do
    {:ok, a} = Agent.start(fn -> 1 end)
    Agent.get(a, fn n -> n end)
  end
end

defmodule Main do
  def main() do
    IO.inspect(DiskStore.start())
  end
end
''',
 'file_write': '''
defmodule Probe do
  def main() do
    case File.write("probe.txt", "x") do
      :ok -> IO.puts("written")
      {:error, reason} -> IO.inspect(reason)
    end
  end
end
''',
}
for name, text in progs.items():
    path = f'.diag/p/{name}.alc'
    open(path, 'w').write(text.lstrip())
    r = subprocess.run(['alchem', 'run', path], capture_output=True, text=True)
    print(f'{name}: {(r.stdout + r.stderr).strip().splitlines()[:1]}', flush=True)
for d in ['deflate', 'option_parser', 'password', 'version', 'websocket', 'disk_store']:
    for f in sorted(os.listdir(d)):
        if f.endswith('.alc') and not f.endswith('_test.alc'):
            r = subprocess.run(['alchem', 'check', f'{d}/{f}'], capture_output=True, text=True)
            print(f'check {d}/{f}: {(r.stdout + r.stderr).strip().splitlines()[:1] or "ok"}', flush=True)
# the same file by a path with backslashes, and by an absolute one
for p in ['disk_store\\disk_store.alc', os.path.abspath('disk_store/disk_store.alc')]:
    r = subprocess.run(['alchem', 'check', p], capture_output=True, text=True)
    print(f'check {p}: {(r.stdout + r.stderr).strip().splitlines()[:1] or "ok"}', flush=True)
