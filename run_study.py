"""Finite authored sensitivity diagnostic; see frozen PROTOCOL.md before execution."""
from pathlib import Path
import argparse
import hashlib
import itertools
import json
import math
import subprocess
import sys
import time
import traceback

import numpy as np

ROOT = Path(__file__).resolve().parent
MODELS = ('independent', 'common', 'opposed', 'strong_common')
AMPLITUDES = (0.0, 0.25, 0.75, 1.5)
BETAS = (-2, -5)
METHODS = ('direct', 'compatible', 'conditional', 'mixture', 'dependency', 'literal_score')
DENOMINATOR = 2 * 8**8
STATES = np.arange(256, dtype=np.int64)
BITS = ((STATES[:, None] >> np.arange(8)) & 1).astype(np.int64)


def write(path, value):
    path.write_text(json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def case_id(layout, model, amplitude, beta):
    return f'l{layout:02d}-{model}-a{amplitude:.2f}-b{abs(beta)}'


def census():
    return list(itertools.product(range(12), MODELS, AMPLITUDES, BETAS))


def geometry(layout):
    stations = np.array([
        [220*(j % 4) + 5*((3*j+layout) % 11-5),
         220*(j // 4) + 5*((5*j+2*layout) % 11-5)]
        for j in range(8)
    ], dtype=np.int64)
    origins = np.array([[x, y] for y in (0, 110, 220) for x in range(0, 661, 110)], dtype=np.int64)
    squared = ((origins[:, None, :] - stations[None, :, :])**2).sum(axis=2)
    nearby = [sorted([j for j in range(8) if squared[i, j] <= 600**2],
                     key=lambda j: (int(squared[i, j]), j))[:3] for i in range(21)]
    local = [sorted(set().union(*(set(n) for n in nearby if f in n))) for f in range(8)]
    return stations, origins, np.sqrt(squared)/1000, nearby, local


def weights(layout, model):
    base = np.array([3+(j+layout) % 3 for j in range(8)], dtype=np.int64)
    if model == 'independent':
        values = 2*np.prod(np.where(BITS, base, 8-base), axis=1)
    else:
        direction = np.array([(-1)**j for j in range(8)]) if model == 'opposed' else np.ones(8, dtype=np.int64)
        scale = 2 if model == 'strong_common' else 1
        values = np.zeros(256, dtype=np.int64)
        for z in (-1, 1):
            p = base + z*scale*direction
            assert np.all((p >= 1) & (p <= 7))
            values += np.prod(np.where(BITS, p, 8-p), axis=1)
    assert int(values.sum()) == DENOMINATOR and np.all(values > 0)
    return base, values


def shocks(local, amplitude):
    values = np.zeros((256, 8))
    for g, indices in enumerate(local):
        neighbors = [j for j in indices if j != g]
        if not neighbors:
            continue
        signed = 2*BITS[:, neighbors]-1
        signs = np.array([(-1)**(j+g) for j in neighbors])
        interaction = (2*BITS[:, neighbors[0]]-1)*(2*BITS[:, neighbors[-1]]-1)/4
        values[:, g] = amplitude*((signed*signs).sum(axis=1)/len(neighbors) + interaction)
    return values


def key_for(indices):
    mask = sum(1 << j for j in indices)
    return STATES & mask


def conditional_mean(values, keys, integer_weights):
    """Return each row's exact finite-distribution conditional mean, in float arithmetic."""
    denominator = np.bincount(keys, weights=integer_weights, minlength=256)
    if values.ndim == 1:
        numerator = np.bincount(keys, weights=integer_weights*values, minlength=256)
        return numerator[keys]/denominator[keys]
    return np.column_stack([conditional_mean(values[:, j], keys, integer_weights)
                            for j in range(values.shape[1])])


def choice(utility, availability):
    """Stable logit, including the outside alternative with utility zero."""
    masked = np.where(availability, utility, -np.inf)
    maximum = np.maximum(0.0, masked.max(axis=1))
    e = np.where(availability, np.exp(masked-maximum[:, None]), 0.0)
    outside = np.exp(-maximum)
    denominator = outside+e.sum(axis=1)
    return e/denominator[:, None], outside/denominator


def evaluate(layout, model, amplitude, beta, detailed=False):
    stations, origins, distances, nearby, local = geometry(layout)
    base, counts = weights(layout, model)
    probability = counts/DENOMINATOR
    h = shocks(local, amplitude)
    intercept = np.array([-.2+.1*((g+layout) % 5) for g in range(8)]) + .3*base/8
    local_keys = [key_for(indices) for indices in local]
    conditional_h = [conditional_mean(h, keys, counts) for keys in local_keys]
    origin_values = {m: np.zeros((21, 8)) for m in METHODS}
    state_values = {m: np.zeros((256, 8)) for m in METHODS}
    outside_values = []
    dependency_sizes = []
    for i, alternatives in enumerate(nearby):
        constants = intercept[alternatives] + beta*distances[i, alternatives]
        p, p0 = choice(constants[None, :]+h[:, alternatives], BITS[:, alternatives])
        assert np.max(np.abs(p.sum(axis=1)+p0-1)) < 1e-10
        outside_values.append(float(probability @ p0))
        full = np.zeros((256, 8))
        full[:, alternatives] = p
        origin_values['direct'][i] = probability @ full
        state_values['direct'] += full/21
        compatible_h = conditional_mean(h, key_for(alternatives), counts)
        compatible_choice, _ = choice(constants[None, :]+compatible_h[:, alternatives], BITS[:, alternatives])
        for column, f in enumerate(alternatives):
            literal = compatible_choice[:, column]*np.exp(h[:, f]-compatible_h[:, f])
            origin_values['literal_score'][i, f] = probability @ literal
            state_values['literal_score'][:, f] += literal/21
            for method, averaged_h in [('compatible', compatible_h), ('conditional', conditional_h[f])]:
                replacement = averaged_h[:, alternatives].copy()
                replacement[:, column] = h[:, f]
                estimated, _ = choice(constants[None, :]+replacement, BITS[:, alternatives])
                origin_values[method][i, f] = probability @ estimated[:, column]
                state_values[method][:, f] += estimated[:, column]/21
            mixture = conditional_mean(p[:, column], local_keys[f], counts)
            origin_values['mixture'][i, f] = probability @ mixture
            state_values['mixture'][:, f] += mixture/21
        dependency = sorted(set().union(*(set(local[g]) for g in alternatives)))
        keys = key_for(dependency)
        unique, representatives = np.unique(keys, return_index=True)
        group_weights = np.bincount(keys, weights=counts, minlength=256)[unique]/DENOMINATOR
        cached, _ = choice(constants[None, :]+h[representatives][:, alternatives],
                           BITS[representatives][:, alternatives])
        origin_values['dependency'][i, alternatives] = group_weights @ cached
        dependency_sizes.append(len(unique))
    predictions = {m: origin_values[m].mean(axis=0) for m in METHODS}
    reference = predictions['direct']
    for method in ('mixture', 'dependency'):
        assert np.max(np.abs(predictions[method]-reference)) < 1e-10
    if amplitude == 0:
        for method in ('compatible', 'conditional'):
            assert np.max(np.abs(predictions[method]-reference)) < 1e-10
    result = {
        'id': case_id(layout, model, amplitude, beta), 'layout': layout,
        'model': model, 'amplitude': amplitude, 'beta': beta,
        'stations_m': stations.tolist(), 'origins_m': origins.tolist(),
        'nearby': nearby, 'local': local, 'availability_weight_denominator': DENOMINATOR,
        'availability_weight_numerators': counts.tolist(),
        'station_probabilities': {m: values.tolist() for m, values in predictions.items()},
        'origin_station_probabilities': {m: values.tolist() for m, values in origin_values.items()},
        'outside_direct': float(np.mean(outside_values)),
        'mean_absolute_error': {m: float(np.mean(np.abs(values-reference))) for m, values in predictions.items()},
        'maximum_station_error': {m: float(np.max(np.abs(values-reference))) for m, values in predictions.items()},
        'total_station_mass': {m: float(values.sum()) for m, values in predictions.items()},
        'dependency_states_per_origin': dependency_sizes,
        'full_states_per_origin': 256,
    }
    assert abs(result['outside_direct']+float(reference.sum())-1) < 1e-10
    result['approximation_mass_outside_unit_interval'] = {
        m: not (-1e-10 <= result['total_station_mass'][m] <= 1+1e-10)
        for m in ('compatible', 'conditional', 'literal_score')
    }
    if detailed:
        details = []
        for f, keys in enumerate(local_keys):
            group_counts = np.bincount(keys, weights=counts, minlength=256)
            conditional = {m: conditional_mean(state_values[m][:, f], keys, counts)
                           for m in ('direct', 'compatible', 'conditional', 'mixture')}
            rows = []
            for key in sorted(set(keys.tolist())):
                row_index = int(np.flatnonzero(keys == key)[0])
                rows.append({'local_state_bits': int(key), 'weight_numerator': int(group_counts[key]),
                             'station_choice_conditional_on_local_state':
                             {m: float(v[row_index]) for m, v in conditional.items()}})
            details.append({'focal_station': f, 'local_stations': local[f], 'states': rows})
        result['conditional_audit'] = details
    return result


def analyze(cases):
    primary = [c for c in cases if c['model'] != 'independent' and c['amplitude'] > 0]
    assert len(primary) == 216
    differences = [c['mean_absolute_error']['conditional']-c['mean_absolute_error']['compatible'] for c in primary]
    per_layout = [float(np.mean([d for c, d in zip(primary, differences) if c['layout'] == ell])) for ell in range(12)]
    return {
        'complete_cases': len(cases), 'primary_cases': len(primary),
        'primary_mean_error_difference': float(np.mean(differences)),
        'primary_conditional_lower_error': sum(d < -1e-10 for d in differences),
        'primary_ties': sum(abs(d) <= 1e-10 for d in differences),
        'primary_conditional_higher_error': sum(d > 1e-10 for d in differences),
        'primary_differences_by_layout': per_layout,
        'primary_layout_range': [min(per_layout), max(per_layout)],
        'mean_errors_all_cases': {m: float(np.mean([c['mean_absolute_error'][m] for c in cases])) for m in METHODS},
        'max_equality_control_error': max(c['maximum_station_error'][m] for c in cases for m in ('mixture', 'dependency')),
        'mass_flags': {m: sum(c['approximation_mass_outside_unit_interval'][m] for c in cases) for m in ('compatible', 'conditional', 'literal_score')},
        'scope': 'Finite authored census with known joint probabilities. No empirical city inference, population CI, fitted estimator improvement or original parameter replication.',
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('output')
    args = parser.parse_args()
    protocol = json.loads((ROOT/'PROTOCOL.json').read_text())
    amendment = json.loads((ROOT/'AMENDMENT_01.json').read_text())
    assert sha(ROOT/'AMENDMENT_01.md') == amendment['amendment_md_sha256']
    assert sha(ROOT/'PROTOCOL.md') == protocol['protocol_md_sha256']
    gate_path = ROOT/'sources/visual-reading.json'
    assert gate_path.exists(), 'Visual source gate pending; do not execute scored census.'
    gate = json.loads(gate_path.read_text())
    assert gate.get('complete') is True and gate['paper_sha256'] == protocol['source_pdf_sha256']
    out = ROOT/args.output
    out.mkdir(exist_ok=False)
    write(out/'started.json', {'protocol_sha256': sha(ROOT/'PROTOCOL.json'), 'runner_sha256': sha(Path(__file__)), 'amendment_sha256':sha(ROOT/'AMENDMENT_01.json'),
          'head': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
          'python': sys.version, 'numpy': np.__version__, 'state': 'running'})
    selected = sorted((case_id(*c) for c in census()),
                      key=lambda s: hashlib.sha256(('compatible-state-v1|'+s).encode()).hexdigest())[:12]
    write(out/'audit-selection.json', selected)
    began = time.monotonic()
    try:
        cases = []
        for parameters in census():
            cases.append(evaluate(*parameters, detailed=case_id(*parameters) in selected))
            print(json.dumps({'complete_cases': len(cases), 'total': 384}), flush=True)
        write(out/'cases.json', cases)
        write(out/'summary.json', analyze(cases))
        write(out/'terminal.json', {'complete': True, 'cases': 384, 'protocol_sha256': sha(ROOT/'PROTOCOL.json'), 'amendment_sha256':sha(ROOT/'AMENDMENT_01.json'),
              'output_hashes': {n: sha(out/n) for n in ('cases.json', 'summary.json', 'audit-selection.json')}})
        write(out/'timing.json', {'elapsed_seconds': time.monotonic()-began, 'scope': 'Whole CPU run, not an isolated speed benchmark.'})
    except Exception:
        (out/'FIRST_FAILURE.txt').write_text(traceback.format_exc())
        raise


if __name__ == '__main__':
    main()
