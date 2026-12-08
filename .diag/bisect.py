import subprocess, os
def first(r): return (r.stdout + r.stderr).strip().splitlines()[:1] or 'ok'
os.makedirs('.diag/p', exist_ok=True)
agent_main = '''defmodule Probe do
  def count(): integer do
    {:ok, a} = Agent.start(fn -> 1 end)
    Agent.get(a, fn n -> n end)
  end
  def main() do
    IO.inspect(count())
  end
end
'''
agent_lib = '''defmodule Probe do
  def count(): integer do
    {:ok, a} = Agent.start(fn -> 1 end)
    Agent.get(a, fn n -> n end)
  end
end
'''
decode_lib = '''defmodule Probe do
  def ok?(text: string): boolean do
    case Base.decode64(text) do
      {:ok, _} -> true
      :error -> false
    end
  end
end
'''
plain_lib = '''defmodule Probe do
  def twice(n: integer): integer do
    n * 2
  end
end
'''
user = '''defmodule Main do
  import "agent_lib.alc"
  def main() do
    IO.inspect(Probe.count())
  end
end
'''
for k, t in {'agent_main': agent_main, 'agent_lib': agent_lib, 'decode_lib': decode_lib, 'plain_lib': plain_lib, 'user': user}.items():
    open(f'.diag/p/{k}.alc', 'w').write(t)
for k in ['agent_main', 'agent_lib', 'decode_lib', 'plain_lib', 'user']:
    print(f'check {k}:', first(subprocess.run(['alchem', 'check', f'.diag/p/{k}.alc'], capture_output=True, text=True)), flush=True)
print('run user:', first(subprocess.run(['alchem', 'run', '.diag/p/user.alc'], capture_output=True, text=True)), flush=True)
