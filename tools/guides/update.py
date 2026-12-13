"""Apply the Wowhead guide edits that tools/guides/check.py found, section by section.

    python tools/guides/update.py changed.json [--out pr.md]

changed.json is check.py --json. For each section with changed guides it re-reads those guides and rebuilds the
data file the site uses:
  stats     tools/stats/refresh.py + build_stats.py
  enchants  tools/enchants/refresh.py + build_enchants.py
  talents   tools/talents/refresh.py + build_guides.py
  bis       tools/bis/build_bis.py
A section that fails (a guide changed shape, or a new phrase has no Portuguese yet) is put back as it was and
listed in the report for a person to do. Tier lists are always left to a person: moving a spec is a judgment call.
Writes a Markdown description of what changed to --out, for the pull request.
"""
import argparse
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PY = sys.executable
SECTIONS = {  # kind: (title, files it writes)
    'stats': ('Prioridade de atributos', ['tools/stats/wowhead_stats.json', 'data/stats.json']),
    'enchants': ('Encantamentos e consumíveis', ['tools/enchants/wowhead_enchants.json', 'data/enchants.json',
                                                 'data/spells.json']),
    'talents': ('Talentos', ['tools/talents/wowhead_raw.txt', 'data/talent-builds.json']),
    'bis': ('Pré-BiS', ['data/bis.json', 'data/items.json', 'tools/guides/synced.json', 'tools/bis/names.json']),
}


def run(*args):
    r = subprocess.run([PY, *args], cwd=ROOT, capture_output=True, text=True, encoding='utf-8',
                       env={**__import__('os').environ, 'PYTHONUTF8': '1'})
    if r.returncode:
        raise RuntimeError('\n'.join((r.stdout + r.stderr).strip().split('\n')[-6:]))
    return r.stdout


def restore(files):
    subprocess.run(['git', 'checkout', '--', *files], cwd=ROOT, capture_output=True)


def apply(kind, specs, today):
    if kind == 'stats':
        run('tools/stats/refresh.py', *specs)
        return run('tools/stats/build_stats.py', today)
    if kind == 'enchants':
        run('tools/enchants/refresh.py', *specs)
        return run('tools/enchants/build_enchants.py', today)
    if kind == 'talents':
        builds = json.loads((ROOT / 'data/talent-builds.json').read_text(encoding='utf-8'))['specs']
        pages = sorted({re.search(r'/classes/([a-z-]+/[a-z-]+)/', builds[s]['url']).group(1) for s in specs})
        run('tools/talents/refresh.py', *pages)
        return run('tools/talents/build_guides.py', today)
    if kind == 'bis':
        return run('tools/bis/build_bis.py', *specs)
    raise ValueError(kind)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('changed')
    ap.add_argument('--out', default='pr.md')
    a = ap.parse_args()
    changed = json.loads(Path(a.changed).read_text(encoding='utf-8'))
    today = datetime.date.today().isoformat()

    done, manual = [], []
    for kind, (title, files) in SECTIONS.items():
        rows = [c for c in changed if c['kind'] == kind]
        if not rows:
            continue
        specs = sorted({c['spec'] for c in rows})
        try:
            log = apply(kind, specs, today)
            done.append((title, rows, log))
            print(f'{kind}: updated {", ".join(specs)}')
        except Exception as e:  # noqa: BLE001
            restore(files)
            manual.append((title, rows, str(e)))
            print(f'{kind}: FAILED, left for a person\n{e}', file=sys.stderr)
    tier = [c for c in changed if c['kind'] == 'tier']
    if tier:
        manual.append(('Tier list', tier, 'Mudar uma spec de tier é decisão sua: abra o guia e compare com '
                                          'assets/js/specs.js.'))

    def table(rows):
        return ['| Spec | Nossa data | Wowhead | Guia |', '|---|---|---|---|'] + \
               [f'| {c["spec"]} | {c["ours"] or "—"} | {c["theirs"]} | [abrir]({c["url"]}) |'
                for c in sorted(rows, key=lambda c: c['spec'])]

    lines = ['O Wowhead editou guias que o site usa. Este pull request traz os dados relidos desses guias.',
             'Confira a aba **Files changed** e clique em **Merge** para publicar.', '']
    for title, rows, log in done:
        lines += [f'### {title}', ''] + table(rows) + ['']
        if title == 'Pré-BiS' and log.strip():
            lines += ['<details><summary>Itens que mudaram</summary>', '', '```', log.strip()[-6000:], '```',
                      '</details>', '']
    if manual:
        lines += ['## Precisa de você', '']
        for title, rows, why in manual:
            lines += [f'### {title}', ''] + table(rows) + ['', '```', why, '```', '']
    lines += ['🤖 Generated with [Claude Code](https://claude.com/claude-code)']
    Path(a.out).write_text('\n'.join(lines), encoding='utf-8')
    print(f'{len(done)} section(s) updated, {len(manual)} left for a person')


if __name__ == '__main__':
    main()
