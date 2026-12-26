#!/usr/bin/env python3
"""Hermetic exact computation and combinatorial witness verification for
curling-number-conjecture-partial.

Computes all curling numbers, orbits, promoted words, transfer checks,
record-cube witnesses, and finite seed-family counts from first principles
without reading any manuscript or metadata file.
"""

from __future__ import annotations

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from ouropen_emit import Emitter  # noqa: E402


def curling_number(seq: list[int]) -> int:
    """Exact curling number k(seq): max k >= 1 with seq = X + Y^k, Y nonempty."""
    n = len(seq)
    if n == 0:
        return 0
    best = 1
    for p in range(1, n // 2 + 1):
        # Count maximal contiguous repetitions of the length-p suffix.
        reps = 1
        while (reps + 1) * p <= n:
            start = n - (reps + 1) * p
            prev = seq[start : start + p]
            if prev == seq[n - p : n]:
                reps += 1
            else:
                break
        if reps > best:
            best = reps
    return best


def curling_orbit(seed: list[int], steps: int) -> tuple[list[int], list[int]]:
    """Return (S(seed, steps), [k(S(seed, 0)), ..., k(S(seed, steps - 1))])."""
    w = list(seed)
    ks: list[int] = []
    for _ in range(steps):
        kv = curling_number(w)
        ks.append(kv)
        w.append(kv)
    return w, ks


def promoted_word(floor: int, length: int) -> list[int]:
    """Compute promotedWord(floor, length): starts empty, appends max(floor, k(V))."""
    w: list[int] = []
    for _ in range(length):
        w.append(max(floor, curling_number(w)))
    return w


def transfers(rev_word: list[int]) -> bool:
    """Exact replica of Lean's backward-cube transfer overlap predicate.

    `rev_word` stores the target suffix in reverse order (most recent entry first).
    """
    m = len(rev_word)
    for p in range(m):
        if p == 0 or m <= 2 * p:
            continue
        limit = min(2 * p, m - p)
        if not any(rev_word[b] != rev_word[p + b] for b in range(limit)):
            return False
    return True


def has_factor(seq: list[int], pat: list[int]) -> bool:
    m = len(pat)
    for i in range(len(seq) - m + 1):
        if seq[i : i + m] == pat:
            return True
    return False


def count_overlapping_22(seq: list[int]) -> int:
    return sum(1 for i in range(len(seq) - 1) if seq[i] == 2 and seq[i + 1] == 2)


def steps_to_one(seed: list[int], cap: int = 500) -> int:
    w = list(seed)
    for step in range(cap):
        kv = curling_number(w)
        if kv == 1:
            return step
        w.append(kv)
    raise RuntimeError(f'Seed {seed} did not reach 1 within {cap} steps')


def main() -> None:
    em = Emitter(HERE / 'numbers.json')

    # 1. Promoted-word overshoot hierarchies (a = 2 -> 41, a = 3 -> 342 -> 85).
    p2_v: list[int] = []
    while curling_number(p2_v) <= 3:
        p2_v.append(max(2, curling_number(p2_v)))
    p2_len = len(p2_v)
    k_p2_41 = curling_number(p2_v)
    p2_max_before = max(curling_number(p2_v[:i]) for i in range(1, p2_len))
    em.check('promoted2_overshoot_at_41', p2_len == 41 and k_p2_41 == 4 and p2_max_before <= 3,
             f'first >3 at len={p2_len}, k={k_p2_41}, max before={p2_max_before}')
    em.emit('p2_overshoot_len', p2_len, note='First length where promotedWord(2, t) has curling number > 3')
    em.emit('p2_overshoot_k', k_p2_41, note='Curling number k(promotedWord(2, 41))')
    em.emit('p2_run_len', p2_len + 1, note='Run length 42 = 41 + 1 in binary_run_has_crossing_cube')

    p3_v: list[int] = []
    while curling_number(p3_v) <= 4:
        p3_v.append(max(3, curling_number(p3_v)))
    p3_len = len(p3_v)
    k_p3_342 = curling_number(p3_v)
    p3_max_before = max(curling_number(p3_v[:i]) for i in range(1, p3_len))
    root4_bound = (p3_len - 1) // 4
    em.check('promoted3_overshoot_at_342', p3_len == 342 and k_p3_342 == 5 and p3_max_before <= 4,
             f'first >4 at len={p3_len}, k={k_p3_342}, max before={p3_max_before}')
    em.check('fourth_power_root_bound_85', root4_bound == 85,
             f'floor((p3_len - 1) / 4) = {root4_bound}')
    em.emit('p3_overshoot_len', p3_len, note='First length where promotedWord(3, t) has curling number > 4')
    em.emit('p3_overshoot_k', k_p3_342, note='Curling number k(promotedWord(3, 342))')
    em.emit('fourth_power_bound', root4_bound, note='Upper bound floor(341/4) = 85 on terminal fourth-power root length (attained in promotedWord(3, 340))')

    # Check exact Gijswijt block-construction lengths for a=2 and a=3.
    b0 = [2, 2, 2, 3]
    b1 = b0 * 3 + [3]
    b2 = b1 * 3 + [3]
    em.check('promoted2_block_identity', p2_v == b2 + [3], 'promotedWord(2, 41) = b2 ++ [3]')
    c0 = [3, 3, 3, 3, 4]
    c1 = c0 * 4 + [4]
    c2 = c1 * 4 + [4]
    c3 = c2 * 4 + [4]
    em.check('promoted3_block_identity', p3_v == c3 + [4], 'promotedWord(3, 342) = c3 ++ [4]')
    em.emit('b1_len', len(b1), note='Length of order-2 level-1 block b1 = b0^3 3')
    em.emit('b2_len', len(b2), note='Length of order-2 level-2 block b2 = b1^3 3')
    em.emit('c1_len', len(c1), note='Length of order-3 level-1 block c1 = c0^4 4')
    em.emit('c2_len', len(c2), note='Length of order-3 level-2 block c2 = c1^4 4')
    em.emit('c3_len', len(c3), note='Length of order-3 level-3 block c3 = c2^4 4')

    # 2. Backward-transfer check along the mandatory recurrence chain.
    transfer_chain = [
        [2],
        [2, 2],
        [3, 2, 2, 2],
        [2, 3, 2, 2, 2],
        [2, 2, 3, 2, 2, 2],
        [3, 2, 2, 2, 3, 2, 2, 2],
    ]
    all_transfer = all(transfers(w) for w in transfer_chain)
    em.check('all_chain_words_transfer', all_transfer,
             'All 6 intermediate reversed suffixes pass the backward cube transfer test')
    em.emit('transfer_steps_verified', len(transfer_chain), note='Number of backward-transfer overlap checks along the recurrence chain')

    # 3. Record-cube witness on Gijswijt's seed [1] (find first stage with minimal cube period > 1).
    gij_w, gij_k = curling_orbit([1], 60)
    gij_rec_stage = None
    gij_rec_p = None
    for j in range(60):
        st = gij_w[: 1 + j]
        c_periods = [
            p for p in range(1, len(st) // 3 + 1)
            if st[-p:] == st[-2 * p : -p] == st[-3 * p : -2 * p]
        ]
        if c_periods and min(c_periods) > 1:
            gij_rec_stage = j
            gij_rec_p = min(c_periods)
            break
    assert gij_rec_stage is not None and gij_rec_p is not None
    s44 = gij_w[: 1 + gij_rec_stage]
    cube4 = s44[-3 * gij_rec_p :]
    em.check('gij_stage44_ends_in_cube4',
             gij_rec_stage == 44 and gij_rec_p == 4 and cube4 == [2, 2, 2, 3] * 3 and gij_k[gij_rec_stage] == 3,
             f'First non-trivial record cube at stage={gij_rec_stage}, p={gij_rec_p}, k={gij_k[gij_rec_stage]}')
    em.check('gij_stage40_k_is_2', gij_k[gij_rec_stage - gij_rec_p] == 2,
             f'k(S([1], {gij_rec_stage - gij_rec_p})) = {gij_k[gij_rec_stage - gij_rec_p]}')
    earlier_ok = True
    for j in range(gij_rec_stage):
        st = gij_w[: 1 + j]
        c_periods = [
            p for p in range(1, len(st) // 3 + 1)
            if st[-p:] == st[-2 * p : -p] == st[-3 * p : -2 * p]
        ]
        if c_periods and min(c_periods) > 1:
            earlier_ok = False
    em.check('gij_earlier_cubes_period_le_1', earlier_ok,
             'Every cube before stage 44 in S([1]) has period <= 1')
    bare_t = steps_to_one(cube4)
    em.check('gij_bare_cube_reaches_1_in_2', bare_t == 2 and gij_k[gij_rec_stage + bare_t] == 1,
             f'Bare cube [2,2,2,3]^3 reaches 1 in {bare_t} steps and S([1], {gij_rec_stage + bare_t}) reaches 1')
    s45 = gij_w[: 1 + gij_rec_stage + 1]
    k_s45 = curling_number(s45)
    k_s45_win = curling_number(s45[-2 * gij_rec_p :])
    em.check('gij_stage45_window_agrees', k_s45 == k_s45_win == 2,
             f'k(S([1], 45)) = {k_s45} == k(last 8 entries) = {k_s45_win}')
    gij_b = len([1])
    em.emit('gij_record_stage', gij_rec_stage, note='First non-trivial record-cube stage of seed [1]')
    em.emit('gij_record_period', gij_rec_p, note='Minimal cube period at stage 44 of seed [1]')
    em.emit('gij_bare_steps', bare_t, note='Steps for bare cube (2,2,2,3)^3 to reach curling number 1')
    em.emit('gij_hit_stage', gij_rec_stage + bare_t, note='Stage where seed [1] hits curling number 1 after stage 44')
    em.emit('gij_horizon_lhs', bare_t + 6 * gij_b, note='t + 6B for Gijswijt stage-44 witness (B=1, t=2)')
    em.emit('gij_two_p', 2 * gij_rec_p, note='2p suffix window length for Gijswijt stage-45 witness (p=4)')
    em.emit('gij_horizon_rhs', 3 * gij_rec_p + 2, note='3p + 2 horizon bound for Gijswijt stage-44 witness (p=4)')

    # 4. Crossing-cube witness on binary seed [2,2,3,2,2,2,3,2].
    bin_seed = [2, 2, 3, 2, 2, 2, 3, 2]
    bin_w, bin_k = curling_orbit(bin_seed, 42)
    em.check('bin_seed_42_in_23', all(v in (2, 3) for v in bin_k),
             'All 42 outputs of [2,2,3,2,2,2,3,2] lie in {2, 3}')
    # Find first departure from promotedWord(2, i)
    first_dep = None
    for i in range(42):
        pw = promoted_word(2, i)
        if max(2, curling_number(pw)) != bin_k[i]:
            first_dep = i
            break
    em.check('bin_seed_departure_valid', first_dep is not None and first_dep < 41 and bin_k[first_dep] == 3,
             f'First departure at i={first_dep}, k={bin_k[first_dep] if first_dep is not None else None}')
    # Minimal cube period at departure state
    dep_state = bin_w[: len(bin_seed) + first_dep]
    dep_cube_periods = [
        p for p in range(1, len(dep_state) // 3 + 1)
        if dep_state[-p:] == dep_state[-2 * p : -p] == dep_state[-3 * p : -2 * p]
    ]
    min_dep_p = min(dep_cube_periods)
    em.check('bin_seed_crossing_cube_bound', first_dep < 3 * min_dep_p,
             f'i={first_dep} < 3*p={3 * min_dep_p}')
    em.emit('bin_witness_len', len(bin_seed), note='Length of binary-run witness seed [2,2,3,2,2,2,3,2]')
    em.emit('bin_witness_dep_i', first_dep, note='First departure offset i < 41 for [2,2,3,2,2,2,3,2]')
    em.emit('bin_witness_cube_p', min_dep_p, note='Minimal cube period at departure offset for [2,2,3,2,2,2,3,2]')

    # 5. Exhaustive {2,3}-seed census for lengths L = 1..14 comparing covered families.
    total_23_le14 = 0
    cov_32223_le14 = 0
    cov_232223_le14 = 0
    cov_2223_le14 = 0
    cov_yiyu_le14 = 0
    max_tail_32223_14 = 0
    max_tail_all_14 = 0
    l14_total = 0
    l14_32223 = 0
    l14_232223 = 0
    l14_yiyu = 0

    for length in range(1, 15):
        n_seeds = 1 << length
        for mask in range(n_seeds):
            seed = [2 if ((mask >> (length - 1 - bit)) & 1) == 0 else 3 for bit in range(length)]
            total_23_le14 += 1
            av_32223 = not has_factor(seed, [3, 2, 2, 2, 3])
            av_232223 = not has_factor(seed, [2, 3, 2, 2, 2, 3])
            av_2223 = not has_factor(seed, [2, 2, 2, 3])
            at_most_one_22 = count_overlapping_22(seed) <= 1
            if av_32223:
                cov_32223_le14 += 1
            if av_232223:
                cov_232223_le14 += 1
            if av_2223:
                cov_2223_le14 += 1
            if at_most_one_22:
                cov_yiyu_le14 += 1
            if length == 14:
                l14_total += 1
                if av_32223:
                    l14_32223 += 1
                if av_232223:
                    l14_232223 += 1
                if at_most_one_22:
                    l14_yiyu += 1
            # Compute tail length for lengths <= 12 (all 8190 seeds) cleanly and fast
            if length <= 12:
                t = steps_to_one(seed)
                if t > max_tail_all_14:
                    max_tail_all_14 = t
                if av_32223 and t > max_tail_32223_14:
                    max_tail_32223_14 = t

    em.check('census_total_32766', total_23_le14 == (1 << 15) - 2 == 32766,
             f'Total {{2,3}} seeds of length 1..14 = {total_23_le14}')
    em.check('census_strict_inclusion', l14_yiyu < l14_32223 < l14_232223 < l14_total,
             f'At L=14: yiyu={l14_yiyu} < av32223={l14_32223} < av232223={l14_232223} < total={l14_total}')
    em.emit('census_max_len', 14, note='input_param:max_seed_length_for_family_size_census')
    em.emit('census_total_seeds', total_23_le14, note='Total {2,3} seeds of lengths 1..14')
    em.emit('census_cov_32223', cov_32223_le14, note='{2,3} seeds of lengths 1..14 omitting 3,2,2,2,3')
    em.emit('census_cov_232223', cov_232223_le14, note='{2,3} seeds of lengths 1..14 omitting 2,3,2,2,2,3')
    em.emit('census_cov_2223', cov_2223_le14, note='{2,3} seeds of lengths 1..14 omitting 2,2,2,3')
    em.emit('census_cov_yiyu', f'{cov_yiyu_le14:,}', note='{2,3} seeds of lengths 1..14 with at most one 22')
    em.emit('l14_total', f'{l14_total:,}', note='Total {2,3} seeds of length 14 (2^14)')
    em.emit('l14_cov_32223', f'{l14_32223:,}', note='Length-14 {2,3} seeds omitting 3,2,2,2,3')
    em.emit('l14_cov_232223', f'{l14_232223:,}', note='Length-14 {2,3} seeds omitting 2,3,2,2,2,3')
    em.emit('l14_cov_yiyu', f'{l14_yiyu:,}', note='Length-14 {2,3} seeds with at most one 22')
    em.emit('l14_pct_32223', f'{100.0 * l14_32223 / l14_total:.1f}', note='Percentage of length-14 {2,3} seeds omitting 3,2,2,2,3')
    em.emit('l14_pct_232223', f'{100.0 * l14_232223 / l14_total:.1f}', note='Percentage of length-14 {2,3} seeds omitting 2,3,2,2,2,3')
    em.emit('l14_pct_yiyu', f'{100.0 * l14_yiyu / l14_total:.1f}', note='Percentage of length-14 {2,3} seeds with at most one 22')
    em.emit('tail_census_max_len', 12, note='input_param:max_seed_length_for_exhaustive_tail_census')
    em.emit('tail_max_all_12', max_tail_all_14, note='Max steps to 1 over all {2,3} seeds of length <= 12')
    em.emit('tail_max_32223_12', max_tail_32223_14, note='Max steps to 1 over {2,3} seeds of length <= 12 omitting 3,2,2,2,3')

    em.save()
    print(
        f'compute.py: promoted2(41)={k_p2_41}, promoted3(342)={k_p3_342} (root<=85), '
        f'L=14 coverage yiyu={l14_yiyu}/{l14_total} vs 32223={l14_32223}/{l14_total} '
        f'vs 232223={l14_232223}/{l14_total}, VERIFIED'
    )


if __name__ == '__main__':
    main()
