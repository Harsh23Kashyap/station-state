"""Independent scalar enumeration of the frozen authored model; never imports the runner."""
from pathlib import Path
import hashlib
import json
import math
import sys

ROOT = Path(__file__).resolve().parent
DEN = 2*8**8
TOL = 1e-10
METHODS = ('direct', 'compatible', 'conditional', 'mixture', 'dependency', 'literal_score')


def close(a, b, label):
    assert math.isfinite(a) and math.isfinite(b) and abs(a-b) < TOL, (label, a, b)


def scalar_case(case):
    ell, model, amplitude, beta = (case[k] for k in ('layout', 'model', 'amplitude', 'beta'))
    stations = [[220*(j % 4)+5*((3*j+ell) % 11-5), 220*(j//4)+5*((5*j+2*ell) % 11-5)] for j in range(8)]
    origins = [[x, y] for y in (0, 110, 220) for x in range(0, 661, 110)]
    distances = [[math.hypot(x-a, y-b)/1000 for a, b in stations] for x, y in origins]
    nearby = [sorted([j for j in range(8) if row[j] <= .6], key=lambda j: (row[j], j))[:3] for row in distances]
    local = [sorted({g for row in nearby if f in row for g in row}) for f in range(8)]
    assert case['stations_m'] == stations and case['origins_m'] == origins
    assert case['nearby'] == nearby and case['local'] == local
    base = [3+(j+ell) % 3 for j in range(8)]
    bits = [[(s >> j) & 1 for j in range(8)] for s in range(256)]
    counts = []
    for row in bits:
        if model == 'independent':
            value = 2*math.prod(base[j] if row[j] else 8-base[j] for j in range(8))
        else:
            assert model in ('common', 'opposed', 'strong_common')
            value = 0
            for z in (-1, 1):
                adjusted = [base[j]+z*(2 if model == 'strong_common' else 1)*((-1)**j if model == 'opposed' else 1) for j in range(8)]
                value += math.prod(adjusted[j] if row[j] else 8-adjusted[j] for j in range(8))
        counts.append(value)
    assert sum(counts) == DEN and all(c > 0 for c in counts)
    assert case['availability_weight_numerators'] == counts and case['availability_weight_denominator'] == DEN
    shocks = []
    for row in bits:
        values = []
        for g, indices in enumerate(local):
            others = [j for j in indices if j != g]
            h = 0 if not others else amplitude*(sum((-1)**(j+g)*(2*row[j]-1) for j in others)/len(others)+(2*row[others[0]]-1)*(2*row[others[-1]]-1)/4)
            values.append(h)
        shocks.append(values)
    intercept = [-.2+.1*((g+ell) % 5)+.3*base[g]/8 for g in range(8)]
    cache = {}

    def groups(indices):
        mask = sum(2**j for j in indices)
        if mask not in cache:
            grouped = {}
            for s in range(256):grouped.setdefault(s & mask, []).append(s)
            cache[mask] = grouped
        return cache[mask]

    means = {}
    def shock_means(indices):
        mask = sum(2**j for j in indices)
        if mask not in means:
            means[mask] = {key: [math.fsum(counts[s]*shocks[s][g] for s in states)/sum(counts[s] for s in states) for g in range(8)] for key, states in groups(indices).items()}
        return means[mask], mask

    def choice(s, i, h):
        alternatives = nearby[i]
        utilities = {g: intercept[g]+beta*distances[i][g]+h[g] for g in alternatives if bits[s][g]}
        shift = max([0.0]+list(utilities.values()))
        numbers = {g: math.exp(u-shift) for g, u in utilities.items()}
        outside = math.exp(-shift)
        denominator = outside+math.fsum(numbers.values())
        return [numbers.get(g, 0.0)/denominator for g in range(8)], outside/denominator

    predictions = {m: [[0.0]*8 for _ in origins] for m in METHODS}
    audit = [{'focal_station': f, 'local_stations': local[f], 'states': []} for f in range(8)] if 'conditional_audit' in case else None
    audit_values = {} if audit is not None else None
    outside_all = []
    dependencies = []
    for i, alternatives in enumerate(nearby):
        direct = [choice(s, i, shocks[s]) for s in range(256)]
        outside_all.append(math.fsum(counts[s]*direct[s][1] for s in range(256))/DEN)
        for g in range(8):predictions['direct'][i][g] = math.fsum(counts[s]*direct[s][0][g] for s in range(256))/DEN
        compatible_means, small_mask = shock_means(alternatives)
        for f in alternatives:
            conditional_means, large_mask = shock_means(local[f])
            raw = []
            for s in range(256):
                averaged = compatible_means[s & small_mask]
                all_u = [intercept[g]+beta*distances[i][g]+averaged[g] for g in alternatives if bits[s][g]]
                shift = max([0.0]+all_u)
                denominator = math.exp(-shift)+math.fsum(math.exp(u-shift) for u in all_u)
                numerator = math.exp(intercept[f]+beta*distances[i][f]+shocks[s][f]-shift) if bits[s][f] else 0.0
                raw.append(numerator/denominator)
            predictions['literal_score'][i][f] = math.fsum(counts[s]*raw[s] for s in range(256))/DEN
            vectors = {'direct': [v[0][f] for v in direct]}
            for method, mapping, mask in [('compatible', compatible_means, small_mask), ('conditional', conditional_means, large_mask)]:
                values = []
                for s in range(256):
                    h = list(mapping[s & mask]);h[f] = shocks[s][f]
                    values.append(choice(s, i, h)[0][f])
                vectors[method] = values
                predictions[method][i][f] = math.fsum(counts[s]*values[s] for s in range(256))/DEN
            mixture_values = [0.0]*256
            for key, states in groups(local[f]).items():
                weight = sum(counts[s] for s in states)
                value = math.fsum(counts[s]*vectors['direct'][s] for s in states)/weight
                for s in states:mixture_values[s] = value
            vectors['mixture'] = mixture_values
            predictions['mixture'][i][f] = math.fsum(counts[s]*mixture_values[s] for s in range(256))/DEN
            if audit is not None:
                for key, states in groups(local[f]).items():
                    group_weight = sum(counts[s] for s in states)
                    record = audit_values.setdefault((f, key), {m: 0.0 for m in ('direct', 'compatible', 'conditional', 'mixture')})
                    for method in record:record[method] += math.fsum(counts[s]*vectors[method][s] for s in states)/group_weight/21
        dependency = sorted({j for g in alternatives for j in local[g]})
        grouped = groups(dependency);dependencies.append(len(grouped))
        weighted = [0.0]*8
        for states in grouped.values():
            value = choice(states[0], i, shocks[states[0]])[0]
            group_weight = sum(counts[s] for s in states)
            for g in range(8):weighted[g] += group_weight*value[g]/DEN
        predictions['dependency'][i] = weighted
    expected = {m: [math.fsum(row[g] for row in values)/21 for g in range(8)] for m, values in predictions.items()}
    for m in METHODS:
        for i in range(21):
            for g in range(8):close(predictions[m][i][g], case['origin_station_probabilities'][m][i][g], (case['id'],m,i,g))
        for g in range(8):close(expected[m][g], case['station_probabilities'][m][g], (case['id'],m,g))
    close(math.fsum(outside_all)/21, case['outside_direct'], 'outside')
    close(math.fsum(expected['direct'])+case['outside_direct'], 1.0, 'mass')
    assert dependencies == case['dependency_states_per_origin'] and case['full_states_per_origin'] == 256
    errors = {}
    for m in METHODS:
        differences = [abs(a-b) for a,b in zip(expected[m], expected['direct'])]
        errors[m] = math.fsum(differences)/8
        close(errors[m],case['mean_absolute_error'][m], 'mean error')
        close(max(differences),case['maximum_station_error'][m], 'max error')
        close(math.fsum(expected[m]),case['total_station_mass'][m], 'station mass')
        if m in ('mixture','dependency') or (amplitude == 0 and m in ('compatible','conditional')):assert max(differences) < TOL
    for m in ('compatible','conditional','literal_score'):
        assert case['approximation_mass_outside_unit_interval'][m] == (not (-TOL <= math.fsum(expected[m]) <= 1+TOL))
    if audit is not None:
        for f in range(8):
            actual = case['conditional_audit'][f]
            assert actual['focal_station'] == f and actual['local_stations'] == local[f]
            records = groups(local[f]);assert len(actual['states']) == len(records)
            for row, (key, states) in zip(actual['states'], sorted(records.items())):
                assert row['local_state_bits'] == key and row['weight_numerator'] == sum(counts[s] for s in states)
                expected_values = audit_values.get((f,key), {m:0.0 for m in ('direct','compatible','conditional','mixture')})
                for m,v in expected_values.items():close(v,row['station_choice_conditional_on_local_state'][m], ('conditional audit',f,key,m))
    return errors


def main():
    folder = ROOT/sys.argv[1]
    cases = json.loads((folder/'cases.json').read_text())
    assert len(cases) == 384 and len({c['id'] for c in cases}) == 384
    for c in cases:
        assert c['id'] == f"l{c['layout']:02d}-{c['model']}-a{c['amplitude']:.2f}-b{abs(c['beta'])}"
    expected_specs = {(l,m,a,b) for l in range(12) for m in ('independent','common','opposed','strong_common') for a in (0,.25,.75,1.5) for b in (-2,-5)}
    assert {(c['layout'],c['model'],c['amplitude'],c['beta']) for c in cases} == expected_specs
    selection = sorted((c['id'] for c in cases), key=lambda s: hashlib.sha256(('compatible-state-v1|'+s).encode()).hexdigest())[:12]
    assert json.loads((folder/'audit-selection.json').read_text()) == selection
    assert {c['id'] for c in cases if 'conditional_audit' in c} == set(selection)
    calculated = []
    for n,c in enumerate(cases,1):
        calculated.append(scalar_case(c))
        print(json.dumps({'checked_cases':n,'total':384}),flush=True)
    primary = [(c,e) for c,e in zip(cases,calculated) if c['model']!='independent' and c['amplitude']>0]
    differences = [e['conditional']-e['compatible'] for c,e in primary]
    summary = json.loads((folder/'summary.json').read_text())
    assert len(primary)==216 and summary['primary_cases']==216 and summary['complete_cases']==384
    close(math.fsum(differences)/216,summary['primary_mean_error_difference'],'primary')
    assert summary['primary_conditional_lower_error']==sum(x < -TOL for x in differences)
    assert summary['primary_ties']==sum(abs(x)<=TOL for x in differences)
    assert summary['primary_conditional_higher_error']==sum(x > TOL for x in differences)
    per_layout=[math.fsum(e['conditional']-e['compatible'] for c,e in primary if c['layout']==l)/18 for l in range(12)]
    for a,b in zip(per_layout,summary['primary_differences_by_layout']):close(a,b,'layout primary')
    for a,b in zip([min(per_layout),max(per_layout)],summary['primary_layout_range']):close(a,b,'range')
    for m in METHODS:close(math.fsum(e[m] for e in calculated)/384,summary['mean_errors_all_cases'][m],'all errors')
    close(max(c['maximum_station_error'][m] for c in cases for m in ('mixture','dependency')),summary['max_equality_control_error'],'equality control maximum')
    for m in ('compatible','conditional','literal_score'):
        assert summary['mass_flags'][m] == sum(c['approximation_mass_outside_unit_interval'][m] for c in cases)
    terminal=json.loads((folder/'terminal.json').read_text());assert terminal['complete'] is True and terminal['cases']==384
    protocol=json.loads((ROOT/'PROTOCOL.json').read_text())
    assert hashlib.sha256((ROOT/'PROTOCOL.md').read_bytes()).hexdigest()==protocol['protocol_md_sha256']
    assert terminal['protocol_sha256']==hashlib.sha256((ROOT/'PROTOCOL.json').read_bytes()).hexdigest()
    amendment=json.loads((ROOT/'AMENDMENT_01.json').read_text())
    assert hashlib.sha256((ROOT/'AMENDMENT_01.md').read_bytes()).hexdigest()==amendment['amendment_md_sha256']
    assert terminal['amendment_sha256']==hashlib.sha256((ROOT/'AMENDMENT_01.json').read_bytes()).hexdigest()
    for name,digest in terminal['output_hashes'].items():assert hashlib.sha256((folder/name).read_bytes()).hexdigest()==digest
    report={'passed':True,'cases':384,'full_joint_states_per_case':256,'origins_per_case':21,'origin_station_predictions_per_method':384*21*8,'methods':6,'conditional_case_audits':12,'primary_cases_independently_recomputed':216,'scope':'Independent scalar arithmetic for the same frozen authored model; no external validation or field inference.'}
    (folder/'independent-validation.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps(report))


if __name__=='__main__':main()
