#!/usr/bin/env python3
# Self-test for main.ts: kit public examples + edge cases, vs a Python encoder.
import os, re, random, subprocess, sys
M = os.path.expanduser("~/workspace/make-fun/tiny-rle/main.ts")
K = os.path.expanduser("~/workspace/make-fun/kit-tiny-rle/u-bryanphan-tiny-rle-shortest-node-22-run-length-a7ee009e-kit")
def enc(ls):
    o = []
    for l in ls:
        o.append("".join(str(len(m.group(0))) + m.group(1) for m in re.finditer(r"(.)\1*", l)))
    return "\n".join(o) + "\n"
def run(cid, text):
    for d in ("/input", "/output"):
        for f in os.listdir(d):
            os.remove(os.path.join(d, f))
    open(f"/input/{cid}.in", "w").write(text)
    r = subprocess.run(["node", M], capture_output=True, text=True, timeout=30)
    if r.returncode:
        return False, f"exit {r.returncode}: {r.stderr[:200]}"
    return True, open(f"/output/{cid}.out").read()
p = f = 0
def chk(name, lines, want=None):
    global p, f
    ok, got = run("t-" + name, str(len(lines)) + "\n" + "\n".join(lines) + "\n")
    want = enc(lines) if want is None else want
    if ok and got == want:
        p += 1; print("PASS", name)
    else:
        f += 1; print("FAIL", name, repr(got[:100]), repr(want[:100]))
for cid in ("ex1-brief", "p1-runs", "p2-big"):
    chk("kit-" + cid, open(f"{K}/examples/input/{cid}.in").read().splitlines()[1:],
        open(f"{K}/examples/reference/{cid}.out").read())
chk("one", ["K"]); chk("brief", ["AAABBC", "ZZZZZ", "ABBBAA"])
chk("back", ["AABAA", "ABA", "AAABBBAAA", "XYYYYYXYYYYYX"])
chk("z10k", ["Z" * 10000]); chk("edge10k", ["A" * 9999 + "B", "B" + "A" * 9999])
chk("two10k", ["A" * 5000 + "B" * 5000])
chk("runs", ["AA", "A" * 8, "A" * 11, "A" * 99, "A" * 101])
chk("big", ["A" * 127, "A" * 255, "A" * 512, "A" * 999, "A" * 4096])
chk("mid", ["X" + "A" * 100 + "Y", "X" + "A" * 9999 + "Y"])
chk("alt", ["AB" * 5000, "ZY" * 4999 + "Z"])
chk("abc", ["ABCDEFGHIJKLMNOPQRSTUVWXYZ", "ZYXWVUTSRQPONMLKJIHGFEDCBA"])
chk("z26", ["A" + "Z" * 26 + "A"])
chk("x100", ["A", "B", "A", "A", "C"] * 20)
chk("cross", ["AAA", "AAA", "BBB", "AAA"])
chk("rep", ["HELLO", "HELLO", "WORLD", "HELLO"])
chk("singles", ["ABCDEFGHIJ" * 3])
g = random.Random(42)
rl = lambda n, s="ABCDE": "".join(g.choice(s) for _ in range(n))
chk("r60", [rl(g.randint(1, 300)) for _ in range(60)])
chk("r37", [rl(g.randint(1, 500), "XYZ") for _ in range(37)])
chk("r10k", [rl(10000, "AB") for _ in range(10)])
chk("r3", ["".join(c * g.randint(1, 5) for c in [g.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(3400)])[:10000] for _ in range(5)])
chk("r100", [rl(g.randint(1, 185)) for _ in range(100)])
print(f"{p} passed, {f} failed; main.ts {os.path.getsize(M)} bytes")
sys.exit(1 if f else 0)
