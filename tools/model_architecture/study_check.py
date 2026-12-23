"""Check declared design decisions against native diagrams, not scientific novelty."""
import json
from pathlib import Path

from png_export import inspect_drawio, verify

BASE = ('overview', 'operator_expansion')
TRIGGERS = {'new_core', 'complex', 'requested'}


def require_text(value, field):
    if not isinstance(value, str) or value.strip() in ('', 'pending', '待填写', '待审阅'):
        raise ValueError(f'Missing review text: {field}')


def check_view(root, name, view):
    if view['status'] != 'verified' or not view.get('paths'):
        raise ValueError(f'{name}: missing verification or operator paths')
    xml, png, manifest, layout = (root / view[k] for k in
                                    ('drawio', 'png', 'export_manifest', 'layout_report'))
    result = verify(xml, png, manifest)
    if not result.get('layout_file') or layout.resolve() != (manifest.parent / result['layout_file']).resolve():
        raise ValueError(f'{name}: layout mismatch')
    measured = json.loads(layout.read_text())
    for key in ('edge_label_node_overlaps', 'edge_label_overlaps'):
        if measured.get(key) != []:
            raise ValueError(f'{name}: missing or failed {key}')
    model, _, _ = inspect_drawio(xml)
    cells = model.findall('./root/mxCell')
    labels = {c.get('id'): c.get('value', '') for c in cells if c.get('vertex') == '1'}
    edges = {(c.get('source'), c.get('target')) for c in cells if c.get('edge') == '1'}
    if view.get('graph'):
        graph = json.loads((root / view['graph']).read_text())
        if edges != {(e['source'], e['target']) for e in graph['edges']}:
            raise ValueError(f'{name}: graph/XML edge mismatch')
    for path in view['paths']:
        if not isinstance(path, list) or len(path) < 2:
            raise ValueError(f'{name}: expected an ordered list of native node IDs')
        for a, b in zip(path, path[1:]):
            if a not in labels or b not in labels or (a, b) not in edges:
                raise ValueError(f'{name}: missing edge {a} -> {b}')
    return result['drawio_sha256'], labels


def verify_study(path):
    path = Path(path)
    review = json.loads(path.read_text())
    design = review['design_review']
    require_text(design['comparison'], 'comparison')
    if not design['mechanisms']:
        raise ValueError('Missing mechanism review')
    delivery = review['delivery']
    required = set(BASE)
    marks = []
    for item in design['mechanisms']:
        for field in ('name', 'change', 'reason', 'evidence'):
            require_text(item[field], field)
        triggers = item['triggers']
        if not isinstance(triggers, list) or set(triggers) - TRIGGERS:
            raise ValueError('Unknown detail trigger')
        view = item['view']
        require_text(view, 'view')
        if triggers and view in BASE:
            raise ValueError(f"{item['name']}: separate detail view required")
        required.add(view)
        if 'new_core' in triggers:
            marks.append(item)
    views = delivery['views']
    if not required <= set(delivery['required_views']) or set(delivery['required_views']) != set(views):
        raise ValueError('Register required detail views in delivery.required_views and delivery.views')
    labels, hashes = {}, set()
    for name, view in views.items():
        digest, labels[name] = check_view(path.parent, name, view)
        if digest in hashes:
            raise ValueError(f'{name}: reused diagram')
        hashes.add(digest)
    if not design['tips']:
        require_text(design['no_tips_reason'], 'no_tips_reason')
    for tip in design['tips']:
        for field in ('constraint', 'method', 'benefit', 'scope', 'evidence'):
            require_text(tip[field], field)
    for item in marks + design['tips']:
        require_text(item['marker'], 'marker')
        if item['marker'] not in labels[item['view']].get(item['node'], ''):
            raise ValueError(f"Missing diagram marker: {item['marker']}")
    return list(views)
