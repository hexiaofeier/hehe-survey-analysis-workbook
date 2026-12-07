"""Validate the public package and example links. Python 3.10+, standard library.

The historical example validator separately recomputes all 306 synthetic results.
The current example is then checked against those recomputed results, native chart
references, sheet visibility, package hashes, and local report attachments.
"""
from pathlib import Path
from urllib.parse import unquote, urlsplit
import ast
import csv
import hashlib
import importlib.util
import json
import math
import os
import posixpath
import re
import subprocess
import sys
import zipfile
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
NAME = 'hehe-user-quantitative-research'
SKILL = ROOT / 'skills' / NAME
S = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
N = {'s': S}
ERRORS = []


def check(ok, message):
    if not ok:
        ERRORS.append(message)


def text(path):
    return path.read_text(encoding='utf-8-sig')


def read_book(path):
    sheets = {}
    with zipfile.ZipFile(path) as z:
        check(z.testzip() is None, 'Corrupt workbook: ' + path.name)
        strings = [''.join(e.itertext()) for e in ET.fromstring(z.read('xl/sharedStrings.xml'))] if 'xl/sharedStrings.xml' in z.namelist() else []
        rels = {e.attrib['Id']: e.attrib['Target'] for e in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
        book = ET.fromstring(z.read('xl/workbook.xml'))
        view = book.find('s:bookViews/s:workbookView', N)
        check(view is not None and view.attrib.get('activeTab', '0') == '0', 'Workbook must open at navigation')
        for node in book.findall('s:sheets/s:sheet', N):
            target = rels[node.attrib['{' + R + '}id']]
            part = target.lstrip('/') if target.startswith('/') else posixpath.normpath('xl/' + target)
            xml = ET.fromstring(z.read(part))
            cells = {}
            for c in xml.findall('s:sheetData/s:row/s:c', N):
                typ = c.attrib.get('t')
                v = c.find('s:v', N)
                if typ == 's':
                    value = strings[int(v.text)]
                elif typ == 'inlineStr':
                    value = ''.join(t.text or '' for t in c.findall('.//s:t', N))
                elif v is None:
                    value = ''
                elif typ in {'str', 'e'}:
                    value = v.text or ''
                else:
                    value = float(v.text) if v.text else ''
                check(typ != 'e', 'Excel error: ' + node.attrib['name'] + '!' + c.attrib['r'])
                cells[c.attrib['r']] = value
            sheets[node.attrib['name']] = {'cells': cells, 'state': node.attrib.get('state', 'visible'), 'xml': xml}
        chart_count = sum(bool(re.fullmatch(r'xl/(?:drawings/)?charts/chart\d+\.xml', p)) for p in z.namelist())
    return sheets, chart_count


def package_checks():
    manifest = json.loads(text(ROOT / 'release-manifest.json'))
    expected = {'SKILL.md', 'agents/openai.yaml', 'assets/brief.html',
        'references/analysis-plan-template.md', 'references/basic-statistics.md',
        'references/chart-library-manifest-template.md', 'references/chart-production.md',
        'references/html-brief.md', 'references/sample-cleaning-and-quality.md',
        'references/special-analysis-methods.md', 'references/statistical-methods.md',
        'references/workbook-output-spec.md', 'references/交付核对工具.md',
        'references/图表库制作.md', 'references/样本检查与统计分析.md',
        'references/研究分析文本报告.md', 'scripts/basic_statistics.py',
        'scripts/chart_layout.py', 'scripts/refresh_chart_library.py',
        'scripts/render_brief.py', 'scripts/validate_chart_library.py',
        'scripts/validate_delivery_links.py'}
    check(manifest['entry_skill'] == NAME and manifest['required_skills'] == [], 'Standalone entry/install policy')
    check(manifest['install_policy'] == 'standalone', 'Standalone installation')
    check(set(manifest['optional_skills']) == {'hehe-report-writing', 'hehe-report-presentation'}, 'Optional delivery skills')
    check(set(manifest['required_local_files']) == expected, 'Manifest 22-file scope')
    actual = {p.relative_to(SKILL).as_posix() for p in SKILL.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    check(actual == expected, 'Runtime file scope')
    check([p.name for p in (ROOT / 'skills').iterdir()] == [NAME], 'Single install folder')
    check(re.search(r'^name: ' + NAME + '$', text(SKILL / 'SKILL.md'), re.M), 'Public frontmatter')
    check('$' + NAME in text(SKILL / 'agents/openai.yaml'), 'Public default invocation')
    for name in expected:
        p = SKILL / name
        check(p.is_file(), 'Missing runtime: ' + name)
        if p.is_file():
            check(hashlib.sha256(p.read_bytes()).hexdigest() == manifest['public_sha256'].get(name), 'Runtime hash: ' + name)
            if p.suffix == '.py':
                ast.parse(text(p), filename=name)
    allowed = {'skills', 'scripts', 'docs', 'examples', 'README.md', 'CHANGELOG.md', 'LICENSE', 'release-manifest.json', '.gitignore', '.gitattributes'}
    for p in ROOT.rglob('*'):
        rel = p.relative_to(ROOT)
        if '.git' in rel.parts:
            continue
        check(rel.parts[0] in allowed, 'Unexpected top-level entry: ' + str(rel))
        check(not any(a in {'_本地维护', '90_历史备份', 'node_modules', '__pycache__'} for a in rel.parts), 'Private/cache directory: ' + str(rel))
        if not p.is_file():
            continue
        check('_CO' not in p.name, 'Local-only filename: ' + str(rel))
        check(p.suffix.lower() not in {'.sav', '.zsav', '.env', '.log', '.rar'}, 'Private/raw format: ' + str(rel))
        if p.suffix.lower() not in {'.md', '.json', '.yaml', '.yml', '.py', '.csv', '.svg', '.html', '.jsonl'}:
            continue
        contents = text(p)
        if p.name not in {'validate_package.py', 'validate_legacy_example.py'}:
            check(re.search(r'[A-Z]:[\\/](?:Users|LenovoSoftstore|AI-工作)[\\/]', contents, re.I) is None, 'Machine path: ' + str(rel))
            check(re.search(r'(?<![\w-])(?:tanzi-pro|agentkey)(?![\w-])', contents, re.I) is None, 'Private dependency: ' + str(rel))
            check(re.search(r'gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}|sk-[A-Za-z0-9]{30,}', contents) is None, 'Possible credential: ' + str(rel))
        if p.is_relative_to(SKILL):
            check(re.search(r'(?<![a-z0-9-])(?:survey-analysis-workbook|survey-chart-library)(?![a-z0-9-])', contents) is None, 'Old runtime skill name: ' + str(rel))
            public_names = set(re.findall(r'(?<![a-z0-9-])hehe-[a-z0-9]+(?:-[a-z0-9]+)*', contents))
            check(public_names <= {NAME, 'hehe-report-writing', 'hehe-report-presentation'}, 'Unresolved public Skill reference: ' + str(rel))
        if p.suffix == '.md':
            for url in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)', contents):
                if url.startswith('#') or re.match(r'^[a-z]+:', url, re.I):
                    continue
                # This reference explicitly labels the block as a filename/anchor
                # syntax example. It is not a bundled workbook dependency.
                if rel.as_posix() == 'skills/' + NAME + '/references/研究分析文本报告.md' and url == '综合分析.xlsx':
                    continue
                dest = (p.parent / unquote(url.strip('<>').split('#')[0])).resolve()
                check(dest.is_relative_to(ROOT.resolve()) and dest.exists(), 'Broken Markdown link: ' + str(rel) + ' -> ' + url)
                if p.is_relative_to(SKILL):
                    check(dest.is_relative_to(SKILL.resolve()), 'Reference outside runtime: ' + str(rel))
    return manifest


def current_example_checks():
    from analyze_example import analyze
    example = ROOT / 'examples/integrated-workbook'
    for name in ['integrated-analysis.xlsx', 'analysis-report.md', 'analysis-report.html', 'chart-manifest.json', 'result-map.json', 'README.md']:
        check((example / name).is_file(), 'Current example missing: ' + name)
    if not (example / 'integrated-analysis.xlsx').is_file():
        return {}
    sheets, charts = read_book(example / 'integrated-analysis.xlsx')
    visible = [name for name, item in sheets.items() if item['state'] == 'visible']
    check(visible[:5] == ['阅读与导航', '分析方案', '数据分析结论', '总数据表', '总体图表'], 'Current visible sheet order')
    check(not any('索引' in name for name in sheets), 'No reader-facing result index')
    tab = sheets['总数据表']['xml'].find('s:sheetPr/s:tabColor', N)
    check(tab is not None and tab.attrib.get('rgb', '').upper().endswith('B73F42'), 'Total data tab must be red')
    check(charts > 0, 'Current example must contain native charts')
    expected = {a['id']: a for a in analyze()['results']}
    mapping_path = example / 'result-map.json'
    compared = 0
    if mapping_path.is_file():
        mapping = json.loads(text(mapping_path))
        rows = mapping['results'] if isinstance(mapping, dict) else mapping
        seen = set()
        for item in rows:
            source_id = item['id']
            check(source_id in expected, 'Unknown statistical result ID: ' + source_id)
            if source_id not in expected:
                continue
            seen.add(source_id)
            location = item['location']
            sheet, address = location.rsplit('!', 1)
            sheet = sheet.strip("'")
            value = sheets.get(sheet, {}).get('cells', {}).get(address.replace('$', ''))
            exp = expected[source_id]['result']
            check(isinstance(value, (int, float)) and math.isclose(value, exp, abs_tol=1e-10, rel_tol=1e-10), 'Current result mismatch: ' + source_id)
            compared += 1
        check(seen == set(expected), 'All 306 result locations must be mapped')
    library = SKILL / 'scripts/validate_chart_library.py'
    spec = importlib.util.spec_from_file_location('release_chart_validation', library)
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(library.parent))
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path.pop(0)
    report = module.validate_workbook(example / 'integrated-analysis.xlsx')
    check(report['passed'], 'Native chart validation: ' + json.dumps(report['errors'], ensure_ascii=False))
    check(not report['warnings'], 'Native chart warnings: ' + json.dumps(report['warnings'], ensure_ascii=False))
    html = text(example / 'analysis-report.html')
    ids = re.findall(r'\bid="([^"]+)"', html)
    check('id="sidebar"' in html and 'id="toc"' in html, 'Current HTML sidebar')
    check(len(ids) == len(set(ids)), 'Current HTML duplicate anchors')
    for url in re.findall(r'(?:href|src)="([^"]+)"', html):
        if url.startswith('#'):
            check(unquote(url[1:]) in ids, 'Broken current HTML anchor: ' + url)
        elif not urlsplit(url).scheme:
            check((example / unquote(url.split('#')[0])).exists(), 'Broken current HTML attachment: ' + url)
    check(re.search(r'<(?:script|link)\b[^>]*(?:src|href)="https?://', html) is None, 'Current HTML remote dependency')
    return {'sheets': len(sheets), 'visible_sheets': len(visible), 'native_charts': charts, 'result_cells_checked': compared}


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    manifest = package_checks()
    legacy = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts/validate_legacy_example.py')], capture_output=True, text=True, encoding='utf-8', env={**os.environ, 'PYTHONUTF8': '1', 'PYTHONIOENCODING': 'utf-8'})
    check(legacy.returncode == 0, 'Legacy independent regression: ' + legacy.stdout + legacy.stderr)
    current = current_example_checks()
    output = {'passed': not ERRORS, 'version': manifest['version'], 'runtime_files': len(manifest['required_local_files']), 'legacy_independent_numeric_checks': 306, 'current_example': current, 'errors': ERRORS}
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0 if not ERRORS else 1


if __name__ == '__main__':
    raise SystemExit(main())
