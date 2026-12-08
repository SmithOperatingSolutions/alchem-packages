import subprocess, os, re
def first(r): return (r.stdout + r.stderr).strip().splitlines()[:1] or 'ok'
os.makedirs('.diag/p', exist_ok=True)
src = open('password/password.alc').read()
def nodocs(s): return re.sub(r'\n  @(module)?doc """.*?"""', '', s, flags=re.S)
variants = {
  'as_is': src,
  'no_docs': nodocs(src),
  'no_require': src.replace('  require "alchem" "v0.7.1"\n', ''),
  'no_docs_no_require': nodocs(src).replace('  require "alchem" "v0.7.1"\n', ''),
  'renamed': src.replace('Password', 'Pw'),
}
for k, v in variants.items():
    open(f'.diag/p/{k}.alc', 'w').write(v)
    print(f'check {k}:', first(subprocess.run(['alchem', 'check', f'.diag/p/{k}.alc'], capture_output=True, text=True)), flush=True)
small = {
 'parse_tuple': '''defmodule Probe do
  def ok?(text: string): boolean do
    case {Integer.parse(text), Base.decode64(text, [padding: false])} do
      {{n, ""}, {:ok, _}} -> n > 0
      _ -> false
    end
  end
  def main() do
    IO.inspect(ok?("12"))
  end
end
''',
 'parse_only': '''defmodule Probe do
  def main() do
    case Integer.parse("12") do
      {n, ""} -> IO.inspect(n)
      _ -> IO.puts("no")
    end
  end
end
''',
 'decode_only': '''defmodule Probe do
  def main() do
    case Base.decode64("YWI=") do
      {:ok, t} -> IO.inspect(t)
      :error -> IO.puts("no")
    end
  end
end
''',
}
for k, v in small.items():
    open(f'.diag/p/{k}.alc', 'w').write(v)
    print(f'run {k}:', first(subprocess.run(['alchem', 'run', f'.diag/p/{k}.alc'], capture_output=True, text=True)), flush=True)
