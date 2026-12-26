import os, sys
sys.setrecursionlimit(10000)

def solve_one(U, masks):
    full = (1 << U) - 1
    # dedupe, drop empty and dominated masks
    masks = sorted({m for m in masks if m})
    if not masks:
        return -1 if U else 0
    union = 0
    for m in masks: union |= m
    if union != full:
        return -1
    masks.sort(key=lambda m: (-bin(m).count('1'), m))
    keep = []
    for m in masks:
        if any(m | k == k for k in keep):
            continue
        keep.append(m)
    masks = keep
    # greedy upper bound
    covered, ub = 0, 0
    while covered != full:
        best = max(masks, key=lambda m: (bin(m & ~covered).count('1'), -m))
        covered |= best; ub += 1
    # element -> masks covering it
    by_elem = [[] for _ in range(U)]
    for m in masks:
        mm = m
        while mm:
            b = mm & -mm
            by_elem[b.bit_length() - 1].append(m)
            mm ^= b
    best = [ub]
    maxcov = max(bin(m).count('1') for m in masks)
    # order masks in by_elem by coverage desc
    for lst in by_elem:
        lst.sort(key=lambda m: (-bin(m).count('1'), m))
    seen = {}
    def dfs(covered, depth):
        if covered == full:
            if depth < best[0]: best[0] = depth
            return
        rem = full & ~covered
        # lower bound: ceil(remaining / max new coverage)
        lb = (bin(rem).count('1') + maxcov - 1) // maxcov
        if depth + lb >= best[0]:
            return
        prev = seen.get(covered)
        if prev is not None and prev <= depth:
            return
        seen[covered] = depth
        # pick uncovered element with fewest covering masks (MRV)
        cand = None
        mm = rem
        while mm:
            b = mm & -mm
            lst = by_elem[b.bit_length() - 1]
            if cand is None or len(lst) < len(cand):
                cand = lst
                if len(cand) <= 1: break
            mm ^= b
        for m in cand:
            dfs(covered | m, depth + 1)
    dfs(0, 0)
    return best[0]

def main():
    inp = '/input'
    files = sorted(f for f in os.listdir(inp) if f.endswith('.in')) or sorted(os.listdir(inp))
    name = files[0]
    data = open(os.path.join(inp, name), 'rb').read().split()
    it = iter(data)
    t = int(next(it, b'0'))
    out = []
    for _ in range(t):
        U = int(next(it)); M = int(next(it))
        masks = []
        for _ in range(M):
            k = int(next(it)); mask = 0
            for _ in range(k):
                mask |= 1 << int(next(it))
            masks.append(mask)
        out.append(str(solve_one(U, masks)))
    os.makedirs('/output', exist_ok=True)
    open('/output/' + name[:-3] + '.out', 'w').write('\n'.join(out) + ('\n' if out else ''))

main()
