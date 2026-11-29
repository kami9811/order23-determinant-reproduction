"""Regenerate candidate domains and exclusions for the order-23 symmetry theorem."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from math import comb
import os
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
R = 662_671_875
ARCHIVES = ('symmetry-evidence.zip', 'symmetry-addendum.zip', 'symmetry-source.zip')


def run(argv, cwd, **kwargs):
    return subprocess.run([str(a) for a in argv], cwd=cwd, check=True, **kwargs)


def python(cwd, script, *args, **kwargs):
    return run([sys.executable, '-B', script, *args], cwd, **kwargs)


def build(src, out, *flags):
    run([os.environ.get('CXX', 'c++'), '-O3', '-std=c++17', *flags, src, '-o', out], out.parent)
    return out


def contents(path):
    return json.loads(path.read_text())


def same_lines(a, b):
    assert sorted(a.read_text().splitlines()) == sorted(b.read_text().splitlines()), (a,b)


def prepare(work):
    work.mkdir(parents=True, exist_ok=False)
    for name in ARCHIVES:
        with ZipFile(HERE / name) as archive:
            archive.extractall(work)
        if name == 'symmetry-evidence.zip':
            for line in (work/'SHA256.txt').read_text().splitlines():
                digest, filename = line.split(maxsplit=1)
                assert sha256((work/filename).read_bytes()).hexdigest()==digest, filename
    return work / 'extension_2041', work / 'threshold'


def corners(work, ext, threshold, workers):
    rb = threshold / 'row_bounds'
    python(rb, 'verify_structure.py')
    python(rb, 'fixed_two_trials.py', *range(16), '--seconds', '86400',
           '--directory', work / 'fresh-corners')
    totals = Counter()
    for i in range(16):
        fresh = work / 'fresh-corners' / str(i)
        ref = rb / 'two_fixed' / str(i)
        same_lines(fresh / 'roots.txt', ref / 'roots.txt')
        result = contents(fresh/'result.json')
        assert result['complete'] and result['accepted']==0
        assert result['expanded']==result['discovered']
        signs = contents(fresh/'signs.json')
        expected = contents(ref/'signs.json')
        assert result['squares'] == len(signs)
        assert all(case['status'].startswith('excluded') for case in signs.values())
        def decisions(rows):
            return {key: (case['normalized'], case['status']) for key,case in rows.items()}
        assert decisions(signs) == decisions(expected)
        totals.update(graphs=result['discovered'], squares=len(signs))
    assert totals == dict(graphs=3_080_784, squares=261)
    print('Two marked pairs',dict(totals))


def plus7(work, ext, threshold, workers):
    src = threshold / 'sixhour_20261128'
    rb = threshold / 'row_bounds'
    # This is the global relaxation upper bound on the normalized 22-row minor.
    sys.path.insert(0,str(rb))
    from row_bounds import ehlich
    from minor_pairs import run as regenerate_minor_bound
    minor_bound = rb/'minor_pairs_21.json'
    before = contents(minor_bound)
    regenerate_minor_bound(21,before['threshold'])
    assert contents(minor_bound) == before
    cap = ehlich(22) // 4**21
    assert cap == 94_328_613_281_250_000
    seeds = work / 'seeds'
    python(src, 'check_seeds.py', '7', R, seeds, '--jobs', workers)
    proof = contents(seeds / 'certificate.json')
    assert (proof['roots'],proof['forced_deletions']) == (17376,46)
    exe = build(src/'monotone_engine.cpp',work/'closure','-DMAXDET_WEIGHTED_EDGE=7','-DMAXDET_STRONG_ORIENTATION')
    dest = work/'inclusive'
    dest.mkdir()
    with (seeds/'seeds.txt').open() as inp:
        stats = run([exe,R**2-1,cap,dest,workers,604800],work,stdin=inp,capture_output=True,text=True)
    expanded,total,squares = map(int,stats.stdout.split())
    assert expanded == total and (dest/'cores.bin').stat().st_size == 32*total
    assert squares == len((dest/'squares.txt').read_text().splitlines())
    fresh_squares = (dest/'squares.txt').read_text().splitlines()
    assert len(fresh_squares) == len(set(fresh_squares))
    baseline = set()
    for prefix in ('record-closure', 'record-fast-tail'):
        baseline.update((src/prefix/'squares.txt').read_text().splitlines())
    assert len(baseline) == 4679
    for line in fresh_squares:
        score,key = line.split()
        assert len(key)==64 and int(score) >= R**2
    # Some graph keys can differ by relabeling across search implementations.
    # Every fresh square is therefore tested directly, without importing exclusions.
    python(src,'verify_full.py',dest/'squares.txt',dest/'fresh-signs.json','--mark',7)
    signs=contents(dest/'fresh-signs.json')
    assert len(signs)==squares and all(v['status'].startswith('excluded') for v in signs.values())
    assert all(v['normalized']>R for v in signs.values())
    extra = sorted(set(fresh_squares) - baseline)
    missing = sorted(baseline - set(fresh_squares))
    (work/'square-comparison.json').write_text(json.dumps(dict(
        expanded=expanded, discovered=total, squares=squares, extra=extra, missing=missing,
        decisions=dict(Counter(v['status'] for v in signs.values()))), indent=2)+'\n')
    assert not (missing or extra), 'See square-comparison.json for the keyed differences'
    print('Inclusive +7',expanded,squares,Counter(v['status'] for v in signs.values()))


def transpose_check(ext):
    import numpy as np
    sys.path.insert(0,str(ext))
    from seven_classify import graph, normalized, isomorphic
    words = [w for w in (ext.parent/'evidence/record23_catalog.txt').read_text().splitlines()
             if len(w)==23 and set(w)<={'+','-'}]
    assert len(words)==14*23
    mats=[np.array([[1 if c=='+' else -1 for c in row] for row in words[i:i+23]]) for i in range(0,len(words),23)]
    cat=[graph(normalized(x)) for x in mats]
    matches=[]
    for X in mats:
        g=graph(normalized(X.T))
        ids=[i for i,c in enumerate(cat) if isomorphic(g,c)]
        assert len(ids)==1
        matches.append(ids[0])
    assert matches==[0,2,1,3,5,4,7,6,8,10,9,11,12,13]
    print('Transpose of each catalog class (zero based)',matches,flush=True)


def klein(work, ext, threshold, workers):
    actions=ext/'elementary-two-actions.json'
    original=contents(actions)
    python(ext,'elementary_two.py')
    assert contents(actions)==original
    profiles=ext/'klein-dc-profiles'
    joint=ext/'klein-joint'
    original_profiles=[contents(profiles/f'{i}.json') for i in range(67)]
    old_inputs=[(ext/'klein-input'/f'{i}.txt').read_bytes() for i in range(67)]
    python(ext,'klein_inputs.py')
    assert old_inputs==[(ext/'klein-input'/f'{i}.txt').read_bytes() for i in range(67)]
    exe=build(ext/'klein_joint.cpp',work/'klein-joint')
    sys.path.insert(0,str(ext))
    from klein_dc_profiles import run as rebuild_profiles
    def module(i):
        out=work/f'joint-{i}.txt'
        s=run([exe,ext/'klein-input'/f'{i}.txt',out],ext,capture_output=True,text=True)
        fresh, old = s.stdout.split(), (joint/f'done-{i}.log').read_text().split()
        # Earlier traversal counted extra dead terminals. Compare the three
        # surviving layers and every emitted profile for this action.
        assert fresh[:1] == old[:1] == ['done'] and fresh[2:8] == old[2:8]
        same_lines(out,joint/f'{i}.txt')
        (joint/f'{i}.txt').write_bytes(out.read_bytes())
        rebuild_profiles(i)
        assert contents(profiles/f'{i}.json')==original_profiles[i]
    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(module,range(67)))
    python(ext,'klein_census.py')
    python(ext,'klein_classify.py','klein-dc',38)
    python(ext,'klein_expanded_class.py',19,24)
    python(ext,'klein_controls.py')
    python(ext,'klein_census.py')
    python(ext,'verify_record_factors.py')
    transpose_check(ext)


def five_frames(ext):
    import numpy as np
    sys.path.insert(0,str(ext))
    import five_triple_frames as ff
    ff.main()
    rows=contents(ext/'five-triple-frames.json')
    assert len(rows)==73
    with (ext/'five-triple-jobs.txt').open('w') as out:
        print(len(rows),file=out)
        for v in rows:
            print(v['norm'],*v['matrix'],len(v['a']),len(v['b']),file=out)
            for frame in v['a']+v['b']:
                print(*frame,file=out)


def small(work, ext, threshold, workers):
    python(ext,'involution_domains.py')
    exe=build(ext/'involution_joint.cpp',work/'motion')
    def motion(pair):
        i,j=pair
        line=run([exe,i,j],ext,capture_output=True,text=True).stdout.splitlines()[-1].split()
        sets = list(map(int,(ext/f'invol-dom-{j}.txt').read_text().splitlines()[-1].split()))
        assert len(sets)-1 == sets[0] > 0
        assert line[:3] == ['finished','0',str(sets[0])] and int(line[4]) < R
        leaves = int(line[3])
        return dict(row_frame=i,column_frame=j,sets=sets[0],leaves=leaves,
                    largest_examined_score=int(line[4]) if leaves else None)
    with ThreadPoolExecutor(workers) as pool:
        motions = list(pool.map(motion,[(i,j) for i in range(4) for j in range(i,4)]))
    (work/'motion-report.json').write_text(json.dumps(motions,indent=2)+'\n')
    run([build(ext/'five_triples.cpp',work/'five-contrasts')],ext)
    five_frames(ext)
    final=run([build(ext/'five_triple_joint.cpp',work/'five-signs')],ext,capture_output=True,text=True)
    assert final.stdout.splitlines()[-1].split()[:3]==['done','153512','499254336']
    for name in ['six_triple_frames','six_triple_dc']:
        log=run([build(ext/(name+'.cpp'),work/name)],ext,capture_output=True,text=True)
        print(log.stdout.splitlines()[-1],flush=True)
        if name.endswith('_dc'):
            assert log.stdout.splitlines()[-1].split()[:3]==['done','250327072','8984']
    python(ext,'six_triple_modes.py')
    s=run([build(ext/'six_triple_spectra.cpp',work/'six-spectra')],ext,capture_output=True,text=True)
    assert s.stdout.split()==['jobs','8344','canonical','132','survived','0','squared','norms','0']
    print('Five-transposition and five/six triple exclusions verified.')


def primes(work, ext, threshold, workers):
    # Regenerate the two difficult Fourier cases with the integer convolution implementations.
    s=python(threshold,'audit_cyclic.py',capture_output=True,text=True)
    result=json.loads(s.stdout)
    assert [result[k]['normalized_maximum'] for k in ('C7','C11')]==[641965597,626222539]
    with (work/'prime-rebuilt.json').open('w') as output:
        python(threshold,'prime_symmetries.py',stdout=output)
    assert contents(work/'prime-rebuilt.json')==contents(threshold/'prime_results.json')
    for upper,lower,cut,name in [(4,0,638666000,'five_extended'),(7,5,638666001,'five_middle'),
                                 (16,8,638666001,'five_high')]:
        args=[upper,cut,work/(name+'.json')]
        if lower: args+=['--minimum-exceptions',lower,'--group-bounds']
        python(threshold,'five_weight_classes.py',*args)
        ref=contents(threshold/(name+'.json'))
        cur=contents(work/(name+'.json'))
        assert cur['all_requested_weight_matrices']==ref['all_requested_weight_matrices']
        assert cur['certified_normalized_upper']==ref['certified_normalized_upper']
        (threshold/(name+'.json')).write_bytes((work/(name+'.json')).read_bytes())
    with (work/'prime-certificate.json').open('w') as f:
        python(threshold,'certify_summary.py',stdout=f)
    assert contents(work/'prime-certificate.json')['normalized_maximum_prime_order_at_least_five']==641965597


def compare_mixed_records(ext, family, fresh, centers):
    chunks = ext/'seven-sweep'
    manifests = sorted((contents(p) for p in chunks.glob(f'{family}-*.json')),
                       key=lambda chunk: chunk['start'])
    stop = 0
    expected = set()
    baseline_centers = 0
    for chunk in manifests:
        assert chunk['mixed'] == family and chunk['start'] == stop < chunk['stop']
        rows = (chunks/chunk['file']).read_text().splitlines()
        assert len(rows) == len(set(rows)) == chunk['trace_survivors']
        assert expected.isdisjoint(rows)
        expected.update(rows)
        baseline_centers += chunk['centers']
        stop = chunk['stop']
    jobs = ext/f'seven-triple-mixed{family}-jobs.txt'
    assert stop == len(jobs.read_text().splitlines())
    assert centers == baseline_centers
    assert set(fresh) == expected, ('real centers or instance labels differ',family)


def seven(work, ext, threshold, workers):
    sys.path.insert(0,str(ext))
    from seven_trace_bound import bound, main as trace_bound_on_file
    from seven_classify import classify
    from seven_mixed_patterns import patterns
    assert Counter(j for j,_,_ in patterns())==dict(enumerate([1,2,7,15,23,23,11,4]))
    families=['matching',*[f'mixed{j}' for j in range(1,7)],'7','52','43','322']
    oldjobs={n:(ext/f'seven-triple-{n}-jobs.txt').read_bytes() for n in families}
    python(ext,'seven_triple_patterns.py')
    python(ext,'seven_mixed_patterns.py')
    sizes={n:len(a.splitlines()) for n,a in oldjobs.items()}
    assert sizes['matching']==24 and sum(sizes[k] for k in families[-4:])==3066
    assert [sizes[f'mixed{j}'] for j in range(1,7)]==[636,6396,28728,59874,55128,19056]
    for n in families:
        assert oldjobs[n]==(ext/f'seven-triple-{n}-jobs.txt').read_bytes()
    table=ext/'seven-trace-table.txt'
    with table.open('w') as f:
        for n in range(8):
            for a in range(comb(n,2)+1):
                for b in range(n*(7-n)+1):
                    for c in range(comb(7-n,2)+1):
                        print(n,a,b,c,bound(n,a,b,c),file=f)
    exe=build(ext/'seven_triple_fast.cpp',work/'seven-centers')
    spectra=build(ext/'seven_triple_spectra.cpp',work/'seven-spectra')
    phases=build(ext/'seven_triple_phases.cpp',work/'seven-phases')
    counts={}
    for n in families:
        def interval(lo):
            hi=min(sizes[n],lo+360)
            raw=run([exe,n,lo,hi],ext,capture_output=True,text=True).stdout.splitlines()[-1].split()
            assert raw[:2]==['done',str(hi)],(n,lo,raw)
            lines=(ext/f'seven-triple-{n}-part{lo}-fast-dc.txt').read_text().splitlines()
            assert len(lines)==int(raw[3])
            for line in lines:
                row=list(map(int,line.split()))
                assert len(row)==100 and lo<=row[92]<hi
            return int(raw[2]),lines
        with ThreadPoolExecutor(workers) as pool:
            chunks=list(pool.map(interval,range(0,sizes[n],360)))
        records=sorted({line for _,lines in chunks for line in lines})
        centers = sum(c for c,_ in chunks)
        assert len(records) == sum(len(lines) for _,lines in chunks)
        if n in {f'mixed{j}' for j in range(1,6)}:
            compare_mixed_records(ext,int(n[-1]),records,centers)
        keys=sorted({' '.join(s.split()[:92]) for s in records})
        if n not in {f'mixed{j}' for j in range(1,6)}:
            filename = f'seven-triple-{n}-v2-dc.txt' if n != 'mixed6' else 'seven-triple-mixed6-part0-v2-dc.txt'
            previous = work/(n+'-previous-keys')
            trace_bound_on_file([ext/filename],previous)
            earlier = set(previous.read_text().splitlines())
            assert earlier.issubset(keys), (n,'missing target from the earlier search')
            if n == 'matching':
                assert len(earlier) == 78 and len(keys) == 82
        src=work/(n+'-keys'); src.write_text(''.join(s+'\n' for s in keys))
        raw=work/(n+'-records');raw.write_text(''.join(s+'\n' for s in records))
        passed=work/(n+'-spectra');sols=work/(n+'-phases')
        run([spectra,src,passed],ext);run([phases,passed,sols],ext)
        assigned=classify(n,raw,passed,sols) if sols.stat().st_size else {}
        assert assigned==({f'{R}|{i}':16 for i in [0,1,2,9,10,13]} if n=='mixed3' else {})
        counts[n]={'jobs':sizes[n],'centers':centers,'retained':sum(len(ls) for _,ls in chunks),'classes':assigned}
        print(n,counts[n],flush=True)
    (work/'seven-report.json').write_text(json.dumps(counts,indent=2))


def quarter(work, ext, threshold, workers):
    sys.path.insert(0,str(ext))
    from quarter_dc_sweep import job
    actions=contents(ext/'quarter-classification.json')['actions']
    assert {(a['four_cycles'],a['two_cycles']) for a in actions}=={
        (t,u) for t in (3,4,5) for u in range((23-4*t)//2+1)}
    python(ext,'quarter_limits.py')
    binaries={n:build(ext/(n+'.cpp'),work/n) for n in
              ('quarter_contrasts','quarter_shapes','quarter_real','quarter_dc_shapes','elementary_dc')}
    for t in (3,4,5):
        raw=work/f'gaussian-{t}'; shapes=work/f'shapes-{t}'
        run([binaries['quarter_contrasts'],t,raw],ext)
        run([binaries['quarter_shapes'],t,raw,shapes],ext)
        same_lines(shapes,ext/f'quarter-{t}-shapes.txt')
        number=len(shapes.read_text().splitlines())
        for a in (v for v in actions if v['four_cycles']==t):
            u=a['two_cycles']
            parity=work/f'parity-{t}-{u}'
            s=run([binaries['quarter_real'],t,u,0,number,shapes,parity],ext,capture_output=True,text=True)
            text=s.stdout.splitlines()[-1].split()
            assert text[:6]==['done',str(number),'terminals',str(a['pi_assignments']),'retained',str(a['pi_above_hadamard'])]
            dc=work/f'dc-{t}-{u}.txt'
            with dc.open('w') as f:
                run([binaries['quarter_dc_shapes'],t,u,parity],ext,stdout=f)
            lines=dc.read_text().splitlines(); assert len(lines)==a['dc_profiles']
            if not lines:continue
            ref=ext/f'quarter-{t}-{u}-dc.txt'
            assert dc.read_bytes()==ref.read_bytes()
            def signed(item):
                i,line=item
                inp=job(t,u,line)
                old=ext/f'quarter-dc-{t}-{u}'
                if inp is None:
                    assert contents(old/f'done-{i}.json')['candidates']==0
                    return 0
                jobfile=work/f'job-{t}-{u}-{i}.txt';jobfile.write_text(inp)
                out=work/f'signed-{t}-{u}-{i}.txt'
                stat=run([binaries['elementary_dc'],jobfile,out],ext,capture_output=True,text=True)
                fields=stat.stdout.split()
                count=len(out.read_text().splitlines())
                assert fields[:2]==['done',str(count)] and count==contents(old/f'done-{i}.json')['candidates']
                if count:
                    same_lines(out,old/f'out-{i}.txt')
                    (old/f'out-{i}.txt').write_bytes(out.read_bytes())
                return count
            with ThreadPoolExecutor(workers) as pool:
                assert sum(pool.map(signed,enumerate(lines)))==a['dc_high']
            print('Order four',t,u,len(lines),a['dc_high'],flush=True)
    python(ext,'quarter_spectra.py')
    spectra = contents(ext/'quarter-spectra.json')
    terminal_counts = {tuple(key):count for key,count in spectra['terminals']}
    assert terminal_counts == {(4,2):36,(5,0):45,(5,1):22}
    assert sum(a['dc_profiles'] for a in actions) == 5535
    assert not spectra['surviving'] and not spectra['resolved']



def klein_signs(work, ext, threshold, workers):
    """Regenerate the sign-search inputs from the 2,513 canonical profiles."""
    sys.path.insert(0, str(ext))
    from klein_dc_sweep import assemble
    from klein_cuts import build as projected_job
    from dc_permutations import read as permutations_of
    from klein_filter_invariance import check_job

    plain = build(ext/'elementary_dc.cpp', work/'basic-signs', '-DDC_MAX=14')
    forward = build(ext/'dc_forward.cpp', work/'forward-signs')
    profiles = [contents(ext/'klein-dc-profiles'/f'{i}.json') for i in range(67)]
    ledger = contents(ext/'klein-census.json')['ledger']
    expected = {(i,j) for i,profile in enumerate(profiles) for j in range(len(profile['profiles']))}
    assert len(expected) == len(ledger) == 2513
    assert expected == {(row[0],row[1]) for row in ledger}
    outdir = work/'fresh-signs'
    outdir.mkdir()
    shape_dir = ext/'klein-completion'

    def solve(row):
        i,j,tag,cap,method,count,_ = row
        profile = profiles[i]
        assert profile['profiles'][j] == [tag,cap]
        base = ext/('klein-'+method)/str(i)
        original = base/f'job-{j}.txt'
        if method == 'dc':
            text = assemble(profile['row'], profile['col'], tag, cap)
        else:
            text,_ = projected_job(i,j)
        done = outdir/f'{i}-{j}.json'
        def record(n):
            assert n == count, (i,j,method,n,count)
            done.write_text(json.dumps(dict(action=i,profile=j,method=method,retained=n))+'\n')
            return n
        if text is None:
            assert not original.exists()
            return record(0)
        job = outdir/f'job-{i}-{j}.txt'
        job.write_text(text)
        if original.exists():
            assert original.read_bytes() == job.read_bytes(), (i,j,method,'sign input')
        # The shape generator takes its cut domain from either of these locations.
        for source in ('klein-orbit-dc','klein-cut-dc'):
            cut = ext/source/str(i)/f'job-{j}.txt'
            if method != 'dc' and cut.exists():
                assert cut.read_bytes() == job.read_bytes(), (i,j,source)

        args = []
        if method in ('gram-dc','energy-dc'):
            from klein_completion_shapes import build as shapes
            from klein_completion_bounds import run as certify_bounds
            f,s,lim,grams,labels = shapes(i,j)
            shape_file = shape_dir/f'shapes-{i}-{j}.json'
            rebuilt = dict(action=i,job=j,f=f,scale=s,threshold=lim,
                           r=len(profile['row'])-f,shapes=[g.hex() for g in grams],labels=labels)
            assert rebuilt == contents(shape_file)
            shape_file.write_text(json.dumps(rebuilt))
            bounds_file = shape_dir/f'bounds-{i}-{j}.json'
            old_bounds = contents(bounds_file)
            certify_bounds(i,j)
            bounds = contents(bounds_file)
            assert bounds == old_bounds
            if not bounds['live']:
                return record(0)
        if method in ('orbit-dc','gram-dc','energy-dc'):
            group = permutations_of(job)
            gp = job.with_suffix('.group')
            gp.write_text(str(len(group))+'\n'+''.join(' '.join(map(str,p+q))+'\n' for p,q in group))
            same_lines(gp,original.with_suffix('.group'))
            args.append(gp)
        if method == 'gram-dc':
            live = set(bounds['live'])
            rows = [bytes.fromhex(k) for k,v in labels.items() if v in live]
            assert rows and all(v%4==0 and 0<=v<=16 for z in rows for v in z)
            gr = job.with_suffix('.grams')
            gr.write_text(str(len(rows))+'\n'+''.join(' '.join(str(v//4) for v in z)+'\n' for z in rows))
            same_lines(gr,original.with_suffix('.grams'))
            args.append(gr)
        if method == 'energy-dc':
            from klein_joint_caps import run as caps
            from klein_fixed_letters import run as allowed_letters
            from klein_residual_energy import export
            old = {suffix:original.with_suffix(suffix).read_bytes() for suffix in ('.group','.grams','.energy')}
            python(ext,'completion_integer_search.py',f'{i},{j}')
            caps(i,j)
            allowed_letters(i,j)
            export(i,j)
            for suffix,reference in old.items():
                fresh = original.with_suffix(suffix)
                assert fresh.read_bytes() == reference, (i,j,suffix)
            args.extend([original.with_suffix('.grams'),original.with_suffix('.energy')])
        if args:
            check_job(i,j,method)
        out = job.with_suffix('.solutions')
        with job.with_suffix('.log').open('w') as log:
            s = run([forward if args else plain,job,out,*args],ext,stdout=subprocess.PIPE,stderr=log,text=True)
        n = len(out.read_bytes().splitlines())
        assert s.stdout.split()[:2] == ['done',str(n)]
        if n:
            same_lines(out,base/f'out-{j}.txt')
        return record(n)

    # Spread the long energy jobs through the queue without duplicating work.
    rows = sorted(ledger,key=lambda row: (row[4]=='dc',row[0],row[1]))
    with ThreadPoolExecutor(workers) as pool:
        for k,n in enumerate(pool.map(solve,rows),1):
            if k%100==0: print('Verified sign jobs',k,flush=True)
    assert len(list(outdir.glob('*.json'))) == 2513
    python(ext,'klein_classify.py','klein-dc',38)
    python(ext,'klein_expanded_class.py',19,24)
    python(ext,'klein_controls.py')
    python(ext,'klein_census.py')
    print('All Klein-four signing jobs and catalog controls verified.',flush=True)



def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=STAGES)
    parser.add_argument('work',type=Path,help='new directory to hold all outputs')
    parser.add_argument('--workers',type=int,default=2)
    args=parser.parse_args()
    if not __debug__ or args.workers<1: parser.error('Assertions must be enabled and workers positive.')
    work=args.work.resolve()
    ext,threshold=prepare(work)
    STAGES[args.stage](work,ext,threshold,args.workers)


STAGES={'klein-signs':klein_signs,'primes':primes,'seven':seven,'quarter':quarter,'corners':corners,'plus7':plus7,'klein':klein,'small':small,
        'transpose':lambda work,ext,threshold,workers: transpose_check(ext)}


if __name__=='__main__':
    main()
