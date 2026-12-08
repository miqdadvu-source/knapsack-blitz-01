import sys
import os

# 0/1 knapsack blitz: exact solver, fastest-CPU-time wins.
# Reads one batch from /input/<id>.in (single file in /input), writes answers
# to /output/<id>.out. argv[1]/argv[2] override input/output for local runs.
# Optimizations (measured):
#  - capacity/value DP: explicit reverse loop for small widths, slice
#    comprehension for large widths (crossover ~400).
#  - weight-class top-k pruning: when not all items fit, for each weight w
#    only the floor(W/w) highest-value items can appear in an optimum.


def dp_cap(items, W):
    dp = [0] * (W + 1)
    if W >= 400:
        for w, v in items:
            dp[w:] = [a if a >= b + v else b + v for a, b in zip(dp[w:], dp)]
    else:
        for w, v in items:
            for c in range(W, w - 1, -1):
                nv = dp[c - w] + v
                if nv > dp[c]:
                    dp[c] = nv
    return dp[W]


def dp_val(items, W, V):
    INF = 10 ** 19
    dp = [INF] * (V + 1)
    dp[0] = 0
    if V >= 400:
        for w, v in items:
            dp[v:] = [a if a <= b + w else b + w for a, b in zip(dp[v:], dp)]
    else:
        for w, v in items:
            for s in range(V, v - 1, -1):
                nw = dp[s - v] + w
                if nw < dp[s]:
                    dp[s] = nw
    for s in range(V, -1, -1):
        if dp[s] <= W:
            return s
    return 0


def mitm(items, W):
    # Meet in the middle on the Pareto frontier of each half: a dominated
    # subset can never be part of an optimum, so the frontier of each half
    # suffices. Both frontiers are sorted by weight with strictly
    # increasing values, so a two-pointer merge finds the best pair.
    n = len(items)
    h = n // 2
    fa = frontier(items[:h], W)
    fb = frontier(items[h:], W)
    ans = 0
    j = len(fb) - 1
    for w, v in fa:
        while j >= 0 and fb[j][0] > W - w:
            j -= 1
        if j >= 0:
            t = v + fb[j][1]
            if t > ans:
                ans = t
    return ans


def frontier(items, W):
    states = [(0, 0)]
    for w, v in items:
        shifted = [(sw + w, sv + v) for sw, sv in states if sw + w <= W]
        merged = sorted(states + shifted)
        pruned = []
        best = -1
        for sw, sv in merged:
            if sv > best:
                if pruned and pruned[-1][0] == sw:
                    pruned[-1] = (sw, sv)
                else:
                    pruned.append((sw, sv))
                best = sv
        states = pruned
    return states


def prune_weight_class(items, W):
    buckets = {}
    for w, v in items:
        b = buckets.get(w)
        if b is None:
            buckets[w] = [v]
        else:
            b.append(v)
    out = []
    ap = out.append
    for w, vals in buckets.items():
        k = W // w
        if len(vals) > k:
            vals.sort(reverse=True)
            del vals[k:]
        for v in vals:
            ap((w, v))
    return out


def solve_case(items, W):
    n = len(items)
    if n == 0 or W == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    if n > 100 and W <= 5000:
        items = prune_weight_class(items, W)
        n = len(items)
        total_v = 0
        for _, v in items:
            total_v += v
    cost_cap = n * W
    cost_val = n * total_v
    if n <= 30:
        mitm_cost = 1 << (n // 2 + 1)
        if cost_cap <= mitm_cost and cost_cap <= 2000000:
            return dp_cap(items, W)
        if cost_val <= mitm_cost and cost_val <= 2000000:
            return dp_val(items, W, total_v)
        return mitm(items, W)
    if cost_cap <= 2000000 and cost_cap <= cost_val:
        return dp_cap(items, W)
    if cost_val <= 2000000:
        return dp_val(items, W, total_v)
    if cost_cap <= 2000000:
        return dp_cap(items, W)
    # Frontier fallback: frontier() returns the Pareto states, not the
    # answer, so take the best value (the states are sorted by weight
    # with strictly increasing values, so this is the max value).
    f = frontier(items, W)
    return max(v for _, v in f)


def main():
    argv = sys.argv
    if len(argv) > 1:
        with open(argv[1], 'rb') as f:
            raw = f.read()
        out_path = argv[2] if len(argv) > 2 else None
    else:
        # The harness mounts the batch at /input and /output in its
        # container, but the process driver instead sets
        # MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR to temp dirs; honour
        # the env vars with the mount points as fallback (the null
        # entry's contract). Ignoring them scored 0/4 in grade-local.
        in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
        out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
        try:
            names = os.listdir(in_dir)
        except OSError:
            names = []
        if names:
            name = names[0]
            with open(in_dir + '/' + name, 'rb') as f:
                raw = f.read()
            stem = name[:-3] if name.endswith('.in') else name
            out_path = out_dir + '/' + stem + '.out'
            try:
                os.makedirs(out_dir, exist_ok=True)
            except OSError:
                pass
        else:
            raw = sys.stdin.buffer.read()
            out_path = None
    nums = list(map(int, raw.split()))
    if not nums:
        if out_path:
            with open(out_path, 'wb') as f:
                f.write(b'')
        return
    t = nums[0]
    p = 1
    out = []
    for _ in range(t):
        if p + 1 >= len(nums):
            break
        n = nums[p]
        W = nums[p + 1]
        p += 2
        items = []
        ap = items.append
        for _ in range(n):
            w = nums[p]
            v = nums[p + 1]
            p += 2
            if w <= W and v:
                ap((w, v))
        out.append(str(solve_case(items, W)))
    data = ('\n'.join(out) + '\n').encode() if out else b''
    if out_path:
        with open(out_path, 'wb') as f:
            f.write(data)
    else:
        sys.stdout.buffer.write(data)



if __name__ == "__main__":
    main()
