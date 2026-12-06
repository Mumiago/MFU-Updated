"""Exact maximiser of margin = new(T) - new(A) - conv(A,T) over every legal design pair of one chassis.
Positive margin = tank printing. Returns the argmax designs and re-checks them with eng.margin.
With special.NONE in the module table (the fee layer) the value is an upper bound of the exact margin."""
import copy
import itertools
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import eng as E  # noqa: E402
import special  # noqa: E402

TOL = 1e-9
FREE_CHANGE = '__free_change__'      # stand-in item of the changed-only search, see Prep.build_specials
MULT_SLOTS = ('engine_type_slot', 'armor_type_slot')
ZERO_REQ = ('suspension_type_slot', 'armor_sloping_slot')


def mi(x):
    return int(round(x * 1000))


class Prep:
    """Everything that depends only on (modules, chassis, role pair).
    lean=True: a source-only special is only considered when it lowers cost percent (or the role forces it).
    identical_specials / changed_only: keep only pairs with equal / with some different special slot (floor / changed).
    none_in_targets (required): the switch changes only the rebuild (None or a free part in empty target slots)."""

    def __init__(self, mods, base, ra, rt, max_secondary=None, lean=True, *, none_in_targets, identical_specials=False,
                 changed_only=False):
        if identical_specials and changed_only:
            raise ValueError('identical_specials and changed_only exclude each other')
        self.lean = lean
        self.none_in_targets = bool(none_in_targets)
        self.identical_specials = identical_specials
        self.changed_only = changed_only
        self.layer = special.NONE in mods
        if self.layer and any(c < 0 for m in mods.values() for _, _, c in m['ent']):
            raise ValueError('a negative entry cost breaks the layer bound (it needs every entry cost >= 0)')
        self.mods, self.base, self.ra, self.rt = mods, base, ra, rt
        self.slots = E.CH[base]['slots']
        self.C = E.C_of(base)
        self.specials = sorted(s for s in self.slots if s.startswith('special'))
        self.ns = len(self.specials)
        self.max_secondary = max_secondary
        self.ok = True
        self.tur_a = E.legal(mods, base, 'turret_type_slot', ra)
        self.tur_t = E.legal(mods, base, 'turret_type_slot', rt)
        self.build_turret_gun()
        self.build_simple()
        if self.ok:
            self.build_specials()

    def role_by_gun(self, role):
        return role not in ('plain', 'flame', 'amphibious')

    def build_turret_gun(self):
        mods, base = self.mods, self.base
        out = {}
        for o in self.tur_a:
            ga = E.legal(mods, base, 'main_armament_slot', self.ra, o)
            if self.role_by_gun(self.ra):
                ga = [g for g in ga if self.ra in mods[g]['allow']]
            if not ga:
                continue
            for n in self.tur_t:
                gt = E.legal(mods, base, 'main_armament_slot', self.rt, n)
                if self.role_by_gun(self.rt):
                    gt = [g for g in gt if self.rt in mods[g]['allow']]
                if not gt:
                    continue
                if o == n:
                    tk, tkind = 0.0, 'U'
                else:
                    k = E.match(mods, n, o)
                    tkind, tk = ('N', mods[o]['dis']) if k is None else ('M', k)
                gun = {}
                common = set(ga) & set(gt)
                if common:
                    hi = max(common, key=lambda g: mods[g]['ic'])
                    lo = min(common, key=lambda g: mods[g]['ic'])
                    for g in (hi, lo):
                        gun[('U', mods[g]['ic'], 0.0, 0.0)] = (g, g)
                for a in ga:
                    for t in gt:
                        if a == t:
                            continue
                        k = E.match(mods, t, a)
                        if k is None:
                            gun.setdefault(('N', mods[a]['ic'], mods[a]['dis'], 0.0), (a, t))
                        else:
                            gun[('M', mods[a]['ic'], mods[t]['ic'], k)] = (a, t)
                grant_a = set(mods[o]['grant'].get('special_type_slot_1', []))
                grant_t = set(mods[n]['grant'].get('special_type_slot_1', []))
                key = (tkind, mods[o]['ic'], mods[n]['ic'], tk, tuple(sorted(gun)), frozenset(grant_a), frozenset(grant_t))
                out[key] = (o, n, gun)
        self.tg = [(k, v) for k, v in out.items()]
        if not self.tg:
            self.ok = False

    def build_simple(self):
        mods, base = self.mods, self.base
        self.cls = {}
        for slot in MULT_SLOTS:
            la = E.legal(mods, base, slot, self.ra)
            lt = E.legal(mods, base, slot, self.rt)
            ca, ct = {}, {}
            for m in la:
                ca.setdefault(mi(mods[m]['mu']), []).append(m)
            for m in lt:
                ct.setdefault(mi(mods[m]['mu']), []).append(m)
            self.cls[slot] = (ca, ct)
        self.zero = {}
        for slot in ZERO_REQ + ('radio_slot',):
            if slot not in self.slots:
                continue
            la = E.legal(mods, base, slot, self.ra)
            lt = E.legal(mods, base, slot, self.rt)
            assert all(not mods[m]['mu'] for m in la + lt)
            self.zero[slot] = (la, lt)
        others = set(self.slots) - set(MULT_SLOTS) - set(ZERO_REQ) - {'radio_slot', 'turret_type_slot', 'main_armament_slot'} - set(self.specials)
        assert not others, others

    def build_specials(self):
        mods, base = self.mods, self.base
        cats = set()
        for s in self.specials:
            cats |= set(self.slots[s]['allowed'])

        def leg(role):
            types = E.types_of(base, role)
            res = []
            for n, m in mods.items():
                if m['cat'] not in cats | {'tank_semiautoloader_module', 'tank_autoloader_module'}:
                    continue
                if m['forbid'] & set(types) or (len(types) == 1 and types[0] in m['exact']):
                    continue
                res.append(n)
            return res
        self.sa_leg, self.st_leg = set(leg(self.ra)), set(leg(self.rt))
        al = ('tank_semiautoloader_module', 'tank_autoloader_module')
        layer = self.layer

        def addc(n):
            """Extra charge of one target-only copy of n: its add fee replaces its build price in the scaled bucket."""
            m = mods[n]
            return (m['addfee'] - m['ic']) if layer and 'addfee' in m else 0.0
        items = [n for n in sorted(self.sa_leg | self.st_leg) if mods[n]['mu'] or addc(n) < 0]
        drive = E.drive_key(base, mods)
        forced_a = {'amphibious': drive, 'flame': 'flamethrower'}.get(self.ra)
        forced_t = {'amphibious': drive, 'flame': 'flamethrower'}.get(self.rt)
        for f in (forced_a, forced_t):
            if f and f not in items:
                items.append(f)
        self.al_items = {n for n in items if mods[n]['cat'] in al}
        lim = E.CH[base]['limits']

        def maxn(n):
            top = self.ns
            for l in lim:
                if l.get('module') == n or l.get('category') == mods[n]['cat']:
                    top = min(top, l['count'] - 1)
            if mods[n]['cat'] in al:
                top = 1
            if n == 'flamethrower':
                top = 1
            return top
        cat_lim = {l['category']: l['count'] - 1 for l in lim if l.get('category', '').startswith('tank_secondary')}
        if self.max_secondary is not None:
            for c in cats:
                if c.startswith('tank_secondary'):
                    cat_lim[c] = min(cat_lim.get(c, 99), self.max_secondary)
        # state: (sa, st, u, a, t, alA, alT, secA, secT) -> {(Uic, Aic, Dis, Add): choices}
        states = {(0, 0, 0, 0, 0, 0, 0, 0, 0): {(0.0, 0.0, 0.0, 0.0): ()}}
        same = self.identical_specials
        # changed-only: a part that moves between slots never beats leaving it in place, so the move is skipped
        moves_out = self.changed_only
        for n in items:
            m = mods[n]
            top = maxn(n)
            can_a, can_t = n in self.sa_leg, n in self.st_leg
            is_al = n in self.al_items
            is_sec = m['cat'] in cat_lim
            need_a, need_t = 1 if n == forced_a else 0, 1 if n == forced_t else 0
            add_n = addc(n)
            new = {}
            for key, front in states.items():
                sa, st, u, a, t, ala, alt, seca, sect = key
                for cu in range(0, top + 1 if can_a and can_t else 1):
                    for ca in range(0, (top - cu) + 1 if can_a and not same and (not self.lean or m['mu'] < 0 or need_a) else 1):
                        for ct in range(0, (top - cu) + 1 if can_t and not same else 1):
                            na, nt = cu + ca, cu + ct
                            if na < need_a or nt < need_t:
                                continue
                            if moves_out and ca and ct:
                                continue
                            u2, a2, t2 = u + cu, a + ca, t + ct
                            if u2 + max(a2, t2) > self.ns:
                                continue
                            ala2, alt2 = ala, alt
                            if is_al:
                                if ala and na or alt and nt:
                                    continue
                                ala2 = n if na else ala
                                alt2 = n if nt else alt
                            seca2, sect2 = seca, sect
                            if is_sec:
                                seca2 += na
                                sect2 += nt
                                if seca2 > cat_lim[m['cat']] or sect2 > cat_lim[m['cat']]:
                                    continue
                            k2 = (sa + mi(m['mu']) * na, st + mi(m['mu']) * nt, u2, a2, t2, ala2, alt2, seca2, sect2)
                            slot2 = new.setdefault(k2, {})
                            for (uic, aic, dis, adc), ch in front.items():
                                v = (uic + m['ic'] * cu, aic + m['ic'] * ca, dis + m['dis'] * ca, adc + add_n * ct)
                                if v not in slot2:
                                    slot2[v] = ch + ((n, cu, ca, ct),) if (cu or ca or ct) else ch
            states = {k: pareto(v) for k, v in new.items()}
        # changed-only: one stand-in item for a free real part in a target slot that is None in the source
        if self.changed_only and self.layer:
            free = [n for n in sorted(self.st_leg) if not mods[n]['mu'] and 'addfee' not in mods[n] and n != special.NONE
                    and not special.is_drive(n) and (not mods[n]['allow'] or self.rt in mods[n]['allow'])]
            if free:
                extra = {}
                for key, front in states.items():
                    sa, st, u, a, t, ala, alt, seca, sect = key
                    if a or t or u + 1 > self.ns:
                        continue            # a state that already changes a slot needs no stand-in
                    slot2 = extra.setdefault((sa, st, u, a, t + 1, ala, alt, seca, sect), {})
                    for v, ch in front.items():
                        slot2.setdefault(v, ch + ((FREE_CHANGE, 0, 0, 1),))
                for k2, d2 in extra.items():
                    d1 = states.setdefault(k2, {})
                    for v, ch in d2.items():
                        d1.setdefault(v, ch)
                    states[k2] = pareto(d1)
        col = {}
        for (sa, st, u, a, t, ala, alt, seca, sect), front in states.items():
            if self.changed_only and not (a or t):
                continue
            r = self.ns - u - max(a, t)
            k = (sa, st, r, ala, alt)
            d = col.setdefault(k, {})
            for v, ch in front.items():
                d.setdefault(v, ch)
        self.spec = {k: pareto(v) for k, v in col.items()}
        # fillers: zero-multiplier specials legal on both sides, kept unchanged
        pool = []
        for n in self.sa_leg & self.st_leg:
            m = mods[n]
            if m['mu'] or m['ic'] <= 0 or n == 'flamethrower' or n.startswith('amphibious_drive'):
                continue
            top = self.ns
            for l in lim:
                if l.get('module') == n:
                    top = min(top, l['count'] - 1)
            pool.append((m['ic'], n, top))
        pool.sort(reverse=True)
        chosen = []
        for ic, n, top in pool:
            for _ in range(top):
                if len(chosen) >= self.ns:
                    break
                if E.limit_ok(mods, base, [x for _, x in chosen] + [n]):
                    chosen.append((ic, n))
        self.fill = [0.0]
        for i in range(self.ns):
            self.fill.append(self.fill[-1] + (chosen[i][0] if i < len(chosen) else 0.0))
        self.fill_names = [n for _, n in chosen]
        # merge the "free slots" count away: one front for a positive unchanged coefficient (fillers used), one without
        merged = {}
        for (sa, st, r, ala, alt), front in self.spec.items():
            pos, neg = merged.setdefault((sa, st, ala, alt), ({}, {}))
            for (uic, aic, dis, adc), ch in front.items():
                pos.setdefault((uic + self.fill[r], aic, dis, adc), (ch, r))
                neg.setdefault((uic, aic, dis, adc), (ch, 0))

        def prune(d, want_big_u):
            out = []
            sign = 1 if want_big_u else -1
            for k in sorted(d, key=lambda k: (k[1], k[2], k[3], -sign * k[0])):
                if any(o[1] <= k[1] and o[2] <= k[2] and o[3] <= k[3] and sign * o[0] >= sign * k[0] for o in out):
                    continue
                out.append(k + d[k])
            return out
        self.merged = []
        for k, (pos, neg) in merged.items():
            self.merged.append((k, prune(pos, True), prune(neg, False)))


def pareto(d):
    """Keep entries not dominated by (more Uic, less Aic) AND (less Uic, less Aic): coefficient of Uic can be either sign."""
    if len(d) <= 1:
        return d
    keys = sorted(d)
    keep = {}
    for k in keys:
        # dominated only if another has the same Uic and no more Aic / dismantle / add charge (and differs)
        if any(o != k and o[0] == k[0] and o[1] <= k[1] and o[2] <= k[2] and o[3] <= k[3] for o in keys):
            continue
        keep[k] = d[k]
    return keep


class Result:
    def __init__(self):
        self.best = -1e9
        self.arg = None


def maximise(prep, ba=0.0, bt=0.0, xbonus=0.0, upg_cap=20, none_in_targets=None):
    """Best (bound, source design, target design) of this role pair, or None; none_in_targets overrides the Prep's switch."""
    if not prep.ok:
        return None
    if none_in_targets is None:
        none_in_targets = prep.none_in_targets
    mods, C = prep.mods, prep.C
    layer = prep.layer
    B = C * max(0.0, E.FEE - xbonus)
    tg_cache = {}
    best, arg = -1e18, None

    def turret_gun(ma, mt, ala, alt):
        key = (ma, mt, ala, alt)
        hit = tg_cache.get(key)
        if hit:
            return hit
        d = mt - ma
        cu = -d * ma if d > TOL else d
        bv, ba_ = -1e18, None
        for k, (o, n, gun) in prep.tg:
            tkind, io, inw, tk = k[0], k[1], k[2], k[3]
            if ala and mods[ala]['cat'] not in k[5]:
                continue
            if alt and mods[alt]['cat'] not in k[6]:
                continue
            kt = tk if tkind == 'M' else 0.0
            if tkind == 'U':
                tv = cu * io
            elif tkind == 'M':
                tv = (1 + mt) * inw - (1 + ma) * io
            else:
                tv = -(1 + ma) * io - tk
            for gk, names in gun.items():
                gkind, ia, it, gkc = gk
                if gkind == 'U':
                    gv = cu * ia
                    ksum = kt + B
                elif gkind == 'M':
                    gv = (1 + mt) * it - (1 + ma) * ia
                    ksum = kt + gkc + B
                else:
                    gv = -(1 + ma) * ia - it
                    ksum = kt + B
                v = tv + gv - max(0.0, (1 + mt) * ksum)
                if v > bv:
                    bv, ba_ = v, (o, n, names[0], names[1])
        tg_cache[key] = (bv, ba_)
        return bv, ba_

    def class_slot(slot, ka, kt, cu, ma):
        ca, ct = prep.cls[slot]
        bv, who = None, None
        if ka == kt:
            common = [m for m in ca[ka] if m in ct[kt]]
            if common:
                x = max(common, key=lambda m: cu * mods[m]['ic'])
                bv, who = cu * mods[x]['ic'], (x, x)
        for a in sorted(ca[ka], key=lambda m: (1 + ma) * mods[m]['ic'] + mods[m]['dis']):
            others = [t for t in ct[kt] if t != a]
            if others:
                v = -(1 + ma) * mods[a]['ic'] - mods[a]['dis']
                if bv is None or v > bv:
                    bv, who = v, (a, others[0])
                break
        return bv, who

    def zero_slot(slot, cu, ma):
        la, lt = prep.zero[slot]
        common = [m for m in la if m in lt]
        req = prep.slots[slot]['required']
        bv, who = (None, None) if req else (0.0, (None, None))
        if common:
            x = max(common, key=lambda m: cu * mods[m]['ic'])
            v = cu * mods[x]['ic']
            if bv is None or v > bv:
                bv, who = v, (x, x)
        if req and la:
            for a in sorted(la, key=lambda m: (1 + ma) * mods[m]['ic'] + mods[m]['dis']):
                others = [t for t in lt if t != a]
                if others:
                    v = -(1 + ma) * mods[a]['ic'] - mods[a]['dis']
                    if bv is None or v > bv:
                        bv, who = v, (a, others[0])
                    break
        return bv, who

    simple_cache = {}
    eng_a, eng_t = prep.cls['engine_type_slot']
    arm_a, arm_t = prep.cls['armor_type_slot']
    upg_full = (E.ENG_U + E.ARM_U) * upg_cap
    for ea, et, aa, at in itertools.product(eng_a, eng_t, arm_a, arm_t):
        base_a = ba + (ea + aa) / 1000.0
        base_t = bt + (et + at) / 1000.0
        for (sa, st, ala, alt), pos, neg in prep.merged:
            ma = base_a + sa / 1000.0
            mt = base_t + st / 1000.0
            d = mt - ma
            cu = -d * ma if d > TOL else d
            ck = (ea, et, aa, at, sa, st)
            hit = simple_cache.get((ea, et, aa, at, ma, mt))
            if hit is None:
                e = class_slot('engine_type_slot', ea, et, cu, ma)
                ar = class_slot('armor_type_slot', aa, at, cu, ma)
                if e[0] is None or ar[0] is None:
                    hit = simple_cache[(ea, et, aa, at, ma, mt)] = (None,)
                else:
                    z = {s: zero_slot(s, cu, ma) for s in prep.zero}
                    base_v = e[0] + ar[0] + sum(v[0] for v in z.values())
                    base_v += d * C - (d * (1 + ma) * C if d > TOL else 0.0)
                    if d > TOL:
                        base_v += d * upg_full
                    hit = simple_cache[(ea, et, aa, at, ma, mt)] = (base_v, e[1], ar[1], z)
            if hit[0] is None:
                continue
            tgv, tga = turret_gun(round(ma, 6), round(mt, 6), ala, alt)
            if tga is None:
                continue
            sv = None
            k1 = 1 + ma
            kd = min(1.0, 1 + mt) if layer else 1.0
            for item in (pos if cu > 0 else neg):
                v = cu * item[0] - k1 * item[1] - kd * item[2]
                if item[3]:
                    v -= (1 + mt) * item[3]
                if sv is None or v > sv:
                    sv, sit = v, item
            total = hit[0] + tgv + sv
            if total > best + 1e-12:
                best = total
                arg = (tga, hit[1], hit[2], {s: v[1] for s, v in hit[3].items()}, sit[4], sit[5], d > TOL, ala, alt)
    if arg is None:
        return None
    a, t = rebuild(prep, arg, ba, bt, upg_cap, none_in_targets)
    return best, a, t


def rebuild(prep, arg, ba, bt, upg_cap, none_in_targets=False):
    mods = prep.mods
    (o, n, ga, gt), eng_, arm_, zero, ch, r, ups, ala, alt = arg
    A = {'turret_type_slot': o, 'main_armament_slot': ga, 'engine_type_slot': eng_[0], 'armor_type_slot': arm_[0]}
    T = {'turret_type_slot': n, 'main_armament_slot': gt, 'engine_type_slot': eng_[1], 'armor_type_slot': arm_[1]}
    for s, (x, y) in zero.items():
        if x:
            A[s] = x
        if y:
            T[s] = y
    uni, ao, to = [], [], []
    nfree = 0
    for name, cu, ca, ct in ch:
        if name == FREE_CHANGE:
            nfree += ct
            continue
        uni += [name] * cu
        ao += [name] * ca
        to += [name] * ct
    slots = list(prep.specials)
    # autoloaders must sit in slot 1
    for al in (ala, alt):
        if al:
            for lst in (uni, ao, to):
                if al in lst:
                    lst.remove(al)
                    lst.insert(0, al)
    i = 0
    for m in uni:
        A[slots[i]] = T[slots[i]] = m
        i += 1
    for j in range(max(len(ao), len(to))):
        if j < len(ao):
            A[slots[i]] = ao[j]
        if j < len(to):
            T[slots[i]] = to[j]
        i += 1
    for m in prep.fill_names[:r]:
        if i < len(slots):
            A[slots[i]] = T[slots[i]] = m
            i += 1
    upl = {E.UPS[0]: upg_cap, E.UPS[1]: upg_cap} if ups else {}
    base = prep.base
    ca = base if prep.ra == 'plain' else E.ROLES[base][prep.ra]
    ct = base if prep.rt == 'plain' else E.ROLES[base][prep.rt]
    da, dt = E.design(ca, A, upl, ba), E.design(ct, T, upl, bt)
    for slot in slots[i:i + nfree]:          # stand-in change: a free real part where the source holds None
        cands = special.free_candidates(E, mods, dt, slot)
        if not cands:
            raise LookupError('no free real part for %s in %s (role %s)' % (dt['chassis'], slot, dt['role']))
        dt['mods'][slot] = cands[0]
    if prep.layer:
        da = special.fill(E, mods, da, 'source')
        dt = special.fill(E, mods, dt, 'target', none_in_targets)
    return da, dt


def refill_target(prep, t, none_in_targets):
    """The target t refilled for the switch: each empty special slot gets None (on) or the cheapest free real part (off)."""
    if not prep.layer:
        return t
    out = copy.deepcopy(t)
    for slot in special.special_slots(E, out['base']):
        if out['mods'].get(slot) == special.NONE:
            del out['mods'][slot]
    return special.fill(E, prep.mods, out, 'target', none_in_targets)


def short(d):
    def s(x):
        return x.replace('tank_', '').replace('_main_armament', '').replace('_turret', '_tur').replace('secondary_', 'sec_')
    mods = [s(v) for v in d['mods'].values()]
    return d['chassis'].replace('_tank', '').replace('_chassis', '') + ' [' + ', '.join(mods) + '] up%d/%d b=%+.3f' % (
        d['ups'].get(E.UPS[0], 0), d['ups'].get(E.UPS[1], 0), d['bonus'])
