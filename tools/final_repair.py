"""Finite-domain preference synthesis and independent cross-checks for the paper."""
from functools import cache
import argparse
import hashlib
import json
from pathlib import Path
from itertools import permutations

import numpy as np
from gamepl.language.compiler import compile_tree
from gamepl.players.program_player import ProgramPlayer, node_count
from gamepl.research.dataset import reachable_boards
from gamepl.research.features import board_features
from gamepl.research.verification import analyze_board
from gamepl.research.pl_study.repair import repair_tree
from audit_pl_study import adversarial_outcomes

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / 'outputs/tic_tac_toe/pl_study'
CELLS = tuple(range(9))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def bit_domain():
    """Absolute X/O bitboards, independent of the project's transition functions."""
    lines = (7, 56, 448, 73, 146, 292, 273, 84)
    q, terminals = {}, set()

    @cache
    def solve(x, o, x_turn):
        for marks, score in ((x, 1), (o, -1)):
            if any(marks & mask == mask for mask in lines):
                terminals.add((x, o))
                return score
        if x | o == 511:
            terminals.add((x, o))
            return 0
        actions = {}
        for i in CELLS:
            bit = 1 << i
            if (x | o) & bit:
                continue
            actions[i] = solve(x | bit, o, False) if x_turn else solve(x, o | bit, True)
        sign = 1 if x_turn else -1
        b = tuple(sign * (((x >> i) & 1) - ((o >> i) & 1)) for i in CELLS)
        q[b] = {i: sign * v for i, v in actions.items()}
        return (max if x_turn else min)(actions.values())

    require(solve(0, 0, True) == 0, 'unexpected root value')
    return q, len(terminals)


def priority(rows):
    """Each row is a pair (legal set, allowed set). Return a prefix or None."""
    prefix = []
    while rows:
        blocked = set().union(*(legal - good for legal, good in rows))
        eligible = set().union(*(legal for legal, _ in rows)) - blocked
        if not eligible:
            return None
        m = min(eligible)
        prefix.append(m)
        rows = [(legal, good) for legal, good in rows if m not in legal]
    return prefix


class PermutationAudit:
    """Independent exact feasibility test via intersections of 9! bitsets."""
    def __init__(self):
        p = np.asarray(list(permutations(CELLS)), dtype=np.uint8)
        self.all_bits = (1 << len(p)) - 1
        rank = np.argsort(p, axis=1)
        self.before = {(a, b): int.from_bytes(np.packbits(rank[:, a] < rank[:, b],
                       bitorder='little').tobytes(), 'little') for a in CELLS for b in CELLS if a != b}
        self.queries = self.infeasible = 0
        self.optimized = 0

    @cache
    def mask(self, legal, allowed):
        # A good action must rank above every bad legal action.
        if legal == allowed:
            return self.all_bits
        valid = 0
        for a in allowed:
            ok = self.all_bits
            for b in legal - allowed:
                ok &= self.before[a, b]
            valid |= ok
        return valid

    def check(self, rows, answer):
        possible = self.all_bits
        for legal, allowed in rows:
            possible &= self.mask(legal, allowed)
            if not possible:
                break
        self.queries += 1
        self.infeasible += not possible
        require(bool(possible) == (answer is not None), 'feasibility mismatch')
        if answer is not None:
            require(all(next(a for a in answer if a in legal) in good for legal, good in rows),
                    'invalid ranking witness')

    def minimum_cost(self, rows, old):
        """Intersect all hard constraints, then count satisfied soft constraints."""
        feasible = self.all_bits
        for legal, good in rows:
            feasible &= self.mask(legal, good)
        require(feasible != 0, 'no valid permutation')
        # at_least[k] has a bit for each feasible permutation matching >= k
        # originally correct actions among rows considered so far.
        at_least = [feasible]
        for (legal, good), move in zip(rows, old):
            if move not in good:
                continue
            agrees = self.mask(legal, frozenset([move]))
            at_least.append(0)
            for k in range(len(at_least) - 1, 0, -1):
                at_least[k] |= at_least[k-1] & agrees
        self.optimized += 1
        return len(at_least)-1-max(i for i, bits in enumerate(at_least) if bits)


def least_change(rows, old, checker):
    """Optimize among rankings on a region already known to be feasible."""
    @cache
    def solve(used):
        pending = [(legal, good, move) for (legal, good), move in zip(rows, old)
                   if legal.isdisjoint(used)]
        if not pending:
            return 0, ()
        choices = []
        for a in CELLS:
            active = [(good, move) for legal, good, move in pending if a in legal]
            if not active or any(a not in good for good, _ in active):
                continue
            immediate = sum(move in good and a != move for good, move in active)
            cost, tail = solve(used | {a})
            choices.append((cost + immediate, (a,) + tail))
        return min(choices)
    cost, answer = solve(frozenset())
    require(cost == checker.minimum_cost(rows, old), 'wrong optimal edit count')
    actual = [next(a for a in answer if a in legal) for legal, _ in rows]
    require(all(a in good for a, (_, good) in zip(actual, rows)), 'invalid optimal witness')
    require(cost == sum(a != m and m in g for a, m, (_, g) in zip(actual, old, rows)),
            'wrong witness cost')
    return answer


def refine(tree, boards, q, conserve, checker, optimize=False, tactical=False):
    def visit(t, region):
        if not region:
            return t
        if 'feature' in t:
            i, c = t['feature'], t['threshold']
            lo = [b for b in region if board_features(b,'board_tactics')[i] <= c]
            hi = [b for b in region if board_features(b,'board_tactics')[i] > c]
            return dict(t, left=visit(t['left'],lo), right=visit(t['right'],hi))
        rows = []
        old = []
        keep = True
        for b in region:
            values = q[b]
            move = max(values, key=t['move_preferences'].__getitem__)
            old.append(move)
            best = max(values.values())
            good = frozenset(a for a in values if values[a] == best)
            keep &= move in good
            rows.append((frozenset(values), frozenset([move]) if conserve and move in good else good))
        if keep:
            return t
        order = priority(rows)
        if not optimize:
            checker.check(rows, order)
        if order is not None:
            if optimize:
                order = least_change(rows, old, checker)
            weights = [0.] * 9
            for rank, a in enumerate(order):
                weights[a] = float(9 - rank)
            return {'move_preferences':weights}
        parts = []
        for i in range(45 if tactical else 9):
            for c in ((-.5, .5) if i < 9 else (.5,)):
                lo = [b for b in region if board_features(b,'board_tactics')[i] <= c]
                hi = [b for b in region if board_features(b,'board_tactics')[i] > c]
                if lo and hi:
                    parts.append((abs(len(lo)-len(hi)), i, c, lo, hi))
        _, i, c, lo, hi = min(parts)
        return dict(feature=i,threshold=c,left=visit(t,lo),right=visit(t,hi))
    return visit(tree, boards)


def depth(t):
    return 0 if 'feature' not in t else 1 + max(depth(t[k]) for k in ('left','right'))


def tactical_count(t):
    if 'feature' not in t:
        return 0
    return int(t['feature'] >= 9) + tactical_count(t['left']) + tactical_count(t['right'])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=ROOT/'outputs/tic_tac_toe/final_study')
    out = parser.parse_args().output
    out.mkdir(parents=True,exist_ok=False)
    q, terminals = bit_domain()
    boards = reachable_boards()
    require(set(boards) == set(q) and len(q) == 4520, 'domain mismatch')
    require(all(q[b] == analyze_board(b)['values'] for b in boards), 'oracle mismatch')
    checker = PermutationAudit()
    old = json.loads((RUN/'results.json').read_text())
    records = []
    for seed in [42,7,123,None]:
        base = next(s for s in old['selected'] if s['seed']==(seed or 42) and s['method']=='uniform')
        original = json.loads((RUN/base['path']).read_text())
        if seed is None:
            original['trees'] = [{'move_preferences':[0.]*9}]
        player = ProgramPlayer(original)
        start = original['trees'][0]
        moves = {b:player(b) for b in boards}
        common, _ = repair_tree(start, boards)
        alternatives = {'common':common,'priority':refine(start,boards,q,False,checker)}
        if seed is None:
            alternatives['tactical_priority'] = refine(start,boards,q,False,checker,tactical=True)
        if seed is not None:
            historical = json.loads((RUN/f'seed_{seed}/repaired.json').read_text())
            require(common==historical['trees'][0],'different historical baseline')
            alternatives['retain'] = refine(start,boards,q,True,checker)
            alternatives['min_edit'] = refine(start,boards,q,False,checker,optimize=True)
            def shape(t):
                if 'feature' in t:
                    return t['feature'], t['threshold'], shape(t['left']), shape(t['right'])
                return ()
            require(shape(alternatives['priority']) == shape(alternatives['min_edit']),
                    'optimization changed tree structure')
            alternatives['original'] = start
        for name, tree in alternatives.items():
            program = dict(original,trees=[tree],name=name+' '+str(seed or 'scratch'))
            path = out/f'{seed or "scratch"}_{name}.json'
            path.write_text(json.dumps(program,separators=(',',':'))+'\n')
            policy = ProgramPlayer.load(path)
            compiled, _ = compile_tree(tree,45,'preferences')
            errors = changed = collateral = 0
            for b in boards:
                scores = compiled(board_features(b,'board_tactics'))
                choice = max(q[b],key=scores.__getitem__)
                require(repr(scores)==repr(policy.scores(b)) and choice==policy(b),'compilation mismatch')
                errors += q[b][choice] < max(q[b].values())
                changed += choice != moves[b]
                collateral += choice != moves[b] and q[b][moves[b]] == max(q[b].values())
            worst = adversarial_outcomes(policy)
            if name != 'original':
                require(errors==0 and worst==[0,0],'strategic failure')
            if name=='retain':
                require(collateral==0,'changed an optimal decision')
            record = dict(seed=seed,method=name,nodes=node_count(tree),depth=depth(tree),errors=errors,
                          tactical_splits=tactical_count(tree),
                          changed=changed,collateral=collateral,worst=worst,compiled_mismatches=0,
                          sha256=hashlib.sha256(path.read_bytes()).hexdigest())
            print(seed,name,record['nodes'],depth(tree),errors,changed,collateral,worst,flush=True)
            records.append(record)
    result = dict(decisions=len(q),terminals=terminals,legal_actions=sum(map(len,q.values())),
                  queries=checker.queries,infeasible=checker.infeasible,
                  optimized_leaves=checker.optimized,policies=records)
    print({k:v for k,v in result.items() if k!='policies'})
    (out/'summary.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
