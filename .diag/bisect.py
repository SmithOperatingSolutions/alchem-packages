import subprocess, os
def first(r): return (r.stdout + r.stderr).strip().splitlines()[:1] or 'ok'
os.makedirs('.diag/p', exist_ok=True)
def prog(body, extra=''):
    return f'''defmodule Probe do
{extra}  def verify(password: string, stored: string): boolean do
{body}  end
  def main() do
    IO.inspect(verify("a", "$s$i=1$YWI$YWI"))
  end
end
'''
three = '''    fields = {Integer.parse(stored), Base.decode64(stored, [padding: false]), Base.decode64(password, [padding: false])}
    case fields do
      {{n, ""}, {:ok, salt}, {:ok, key}} -> n > 0 and salt == key
      _ -> false
    end
'''
two = '''    fields = {Integer.parse(stored), Base.decode64(stored, [padding: false])}
    case fields do
      {{n, ""}, {:ok, salt}} -> n > 0 and salt == ""
      _ -> false
    end
'''
two_inline = '''    case {Integer.parse(stored), Base.decode64(stored, [padding: false])} do
      {{n, ""}, {:ok, salt}} -> n > 0 and salt == ""
      _ -> false
    end
'''
decodes = '''    case {Base.decode64(stored, [padding: false]), Base.decode64(password, [padding: false])} do
      {{:ok, salt}, {:ok, key}} -> salt == key
      _ -> false
    end
'''
parse_rest = '''    case {Integer.parse(stored), 1} do
      {{n, ""}, _} -> n > 0
      _ -> false
    end
'''
nested = '''    case String.split(stored, "$") do
      ["", _, count, salt_text, key_text] ->
        case {Integer.parse(count), Base.decode64(salt_text, [padding: false]), Base.decode64(key_text, [padding: false])} do
          {{n, ""}, {:ok, salt}, {:ok, key}} -> n > 0 and salt == key
          _ -> false
        end
      _ -> false
    end
'''
for k, b in {'three': three, 'two': two, 'two_inline': two_inline, 'decodes': decodes, 'parse_rest': parse_rest, 'nested': nested}.items():
    open(f'.diag/p/{k}.alc', 'w').write(prog(b))
    for cmd in ['check', 'run']:
        print(f'{cmd} {k}:', first(subprocess.run(['alchem', cmd, f'.diag/p/{k}.alc'], capture_output=True, text=True)), flush=True)
