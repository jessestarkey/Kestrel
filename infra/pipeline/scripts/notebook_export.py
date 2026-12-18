"""Write each notebook's code cells as Python, so SAST reads them. AI-4.4.1, AI-4.5.2, and AI-4.19.2.

Neither GitLab SAST analyzer lists notebooks among the files it scans, so a training
repository's notebooks would pass unread. This script runs in the training pipeline's
.pre stage. It writes every .ipynb file's code cells to OUT/<path>.py, which the SAST
jobs then scan as artifacts, and turns each IPython escape into the call it stands for:
  !cmd           get_ipython().system('cmd')
  x = !cmd       x = get_ipython().getoutput('cmd')
  %magic args    get_ipython().run_line_magic('magic', 'args')
  %%magic args   get_ipython().run_cell_magic('magic', 'args', '<cell body>')
The training rules in infra/gitlab/semgrep/ml-training.yml match those calls.

It also refuses any notebook committed with output cells, since an output can hold a
printed token or a sample of mission data long after its source line changed. The
training repositories strip outputs on commit, so a notebook with outputs means the hook
was skipped.

Usage: python notebook_export.py ROOT OUT
Exits 1 and lists every notebook with outputs or that does not parse.
"""
import json, os, re, sys

ASSIGN = re.compile(r'^(\s*)([A-Za-z_][\w, ]*)=\s*!(.*)$')


def convert_line(line):
    stripped = line.lstrip()
    indent = line[:len(line) - len(stripped)]
    m = ASSIGN.match(line)
    if m:
        return f"{m.group(1)}{m.group(2).strip()} = get_ipython().getoutput({m.group(3).strip()!r})"
    if stripped.startswith('!'):
        return f"{indent}get_ipython().system({stripped[1:].strip()!r})"
    if stripped.startswith('%') and not stripped.startswith('%%'):
        name, _, args = stripped[1:].partition(' ')
        return f"{indent}get_ipython().run_line_magic({name!r}, {args.strip()!r})"
    return line


def convert_cell(source):
    lines = source.splitlines()
    if lines and lines[0].startswith('%%'):
        name, _, args = lines[0][2:].partition(' ')
        body = '\n'.join(lines[1:]) + '\n'
        return f"get_ipython().run_cell_magic({name!r}, {args.strip()!r}, {body!r})\n"
    return '\n'.join(convert_line(x) for x in lines) + '\n'


def export(path):
    """Return the notebook's code as Python, and a list of problems."""
    try:
        nb = json.load(open(path, encoding='utf-8'))
    except (OSError, ValueError) as e:
        return None, [f'{path}: does not parse as a notebook ({e})']
    problems, parts = [], []
    for i, cell in enumerate(nb.get('cells', [])):
        if cell.get('cell_type') != 'code':
            continue
        if cell.get('outputs'):
            problems.append(f'{path}: cell {i} was committed with outputs')
        src = cell.get('source', '')
        src = ''.join(src) if isinstance(src, list) else src
        parts.append(f'# cell {i}\n' + convert_cell(src))
    return '\n'.join(parts), problems


def run(root, out):
    problems, count = [], 0
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in ('.git', os.path.basename(out)) and not d.startswith('.ipynb_checkpoints')]
        for f in sorted(files):
            if not f.endswith('.ipynb'):
                continue
            path = os.path.join(dirpath, f)
            code, found = export(path)
            problems += found
            if code is not None:
                target = os.path.join(out, os.path.relpath(path, root) + '.py')
                os.makedirs(os.path.dirname(target), exist_ok=True)
                open(target, 'w', encoding='utf-8', newline='\n').write(code)
                count += 1
    return count, problems


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    n, found = run(sys.argv[1], sys.argv[2])
    for p in found:
        print(p)
    print(f'Exported {n} notebooks for SAST')
    sys.exit(1 if found else 0)
