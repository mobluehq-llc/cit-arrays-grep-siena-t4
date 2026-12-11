#!/usr/bin/env python3
"""Standalone checker: parses a CTWedge .ctw and a CSV (value names), checks every
row against every constraint, and checks full t-wise coverage of all valid tuples.
Imports only the standard library. Usage: python3 check_array.py MODEL.ctw ARRAY.csv T"""
import sys, re, csv, itertools

def parse_ctw(path):
    params, cons, sect = [], [], None
    for raw in open(path, encoding="utf-8"):
        line = raw.strip()
        if not line or line.startswith("//") or line.startswith("Model "):
            continue
        if line.startswith("Parameters:"): sect = "p"; continue
        if line.startswith("Constraints:"): sect = "c"; continue
        if sect == "p":
            name, dom = [x.strip() for x in line.split(":", 1)]
            if dom == "Boolean": vals = ["false", "true"]
            elif dom.startswith("{"): vals = [v.strip() for v in dom.strip("{}").split(",")]
            else:
                m = re.fullmatch(r"\[\s*(-?\d+)\s*\.\.\s*(-?\d+)\s*\]", dom)
                if not m: raise SystemExit("unsupported domain: " + line)
                vals = [str(i) for i in range(int(m.group(1)), int(m.group(2)) + 1)]
            params.append((name, vals))
        elif sect == "c":
            m = re.fullmatch(r"#(.*)#", line)
            if not m: raise SystemExit("unsupported constraint line: " + line)
            cons.append(m.group(1).strip())
    return params, cons

TOK = re.compile(r"\s*(==|!=|=>|<=>|=|\(|\)|!|[A-Za-z_][A-Za-z_0-9]*|-?\d+)")
def tokenize(s):
    out, pos = [], 0
    while pos < len(s):
        m = TOK.match(s, pos)
        if not m: raise SystemExit("bad token in: " + s)
        out.append(m.group(1)); pos = m.end()
    return out

def compile_expr(s, names):
    toks = tokenize(s); i = [0]
    def peek(): return toks[i[0]] if i[0] < len(toks) else None
    def eat(): i[0] += 1; return toks[i[0] - 1]
    def kw(t, w): return t is not None and t.lower() == w
    def p_iff():
        l = p_imp()
        while peek() == "<=>":
            eat(); r = p_imp(); l = (lambda a, b: lambda e: a(e) == b(e))(l, r)
        return l
    def p_imp():
        l = p_or()
        if peek() == "=>":
            eat(); r = p_imp(); return (lambda a, b: lambda e: (not a(e)) or b(e))(l, r)
        return l
    def p_or():
        l = p_and()
        while kw(peek(), "or"):
            eat(); r = p_and(); l = (lambda a, b: lambda e: a(e) or b(e))(l, r)
        return l
    def p_and():
        l = p_not()
        while kw(peek(), "and"):
            eat(); r = p_not(); l = (lambda a, b: lambda e: a(e) and b(e))(l, r)
        return l
    def p_not():
        if peek() == "!" or kw(peek(), "not"):
            eat(); x = p_not(); return lambda e: not x(e)
        return p_atom()
    def p_atom():
        if peek() == "(":
            eat(); x = p_iff()
            if eat() != ")": raise SystemExit("missing ) in " + s)
            return x
        a = eat()
        if peek() in ("==", "=", "!="):
            op = eat(); b = eat(); neg = (op == "!=")
            def f(e, a=a, b=b, neg=neg):
                r = (e[a] == b) if a in names else (e[a] == b)
                return (not r) if neg else r
            return f
        if a in names: return lambda e, a=a: e[a] == "true"   # bare Boolean
        raise SystemExit("bad atom %r in %s" % (a, s))
    f = p_iff()
    if i[0] != len(toks): raise SystemExit("trailing tokens in: " + s)
    return f

def main(ctw, csvp, t):
    params, cons = parse_ctw(ctw)
    names = [n for n, _ in params]; doms = [v for _, v in params]
    cfun = [compile_expr(c, set(names)) for c in cons]
    ok = lambda row: all(f(dict(zip(names, row))) for f in cfun)
    print("model: %d parameters, %d constraints; domain sizes %s" % (len(params), len(cons), [len(d) for d in doms]))
    rd = list(csv.reader(open(csvp, newline="")))
    hdr, rows = rd[0], rd[1:]
    if hdr != names: raise SystemExit("MISMATCH header %s vs ctw %s" % (hdr, names))
    bad_val = viol = 0
    for r in rows:
        if len(r) != len(names) or any(v not in doms[k] for k, v in enumerate(r)): bad_val += 1; continue
        if not ok(r): viol += 1
    print("rows: %d (distinct %d); unknown-value rows: %d; constraint-violating rows: %d" % (len(rows), len(set(map(tuple, rows))), bad_val, viol))
    valid = [r for r in itertools.product(*doms) if ok(r)]
    raw = 1
    for d in doms: raw *= len(d)
    print("valid full assignments: %d of %d raw" % (len(valid), raw))
    n = len(names); required = covered = 0
    rowset = [tuple(r) for r in rows if len(r) == n]
    for cols in itertools.combinations(range(n), t):
        req = {tuple(v[c] for c in cols) for v in valid}
        got = {tuple(r[c] for c in cols) for r in rowset}
        required += len(req); covered += len(req & got)
    unc = required - covered
    print("t=%d required interactions (extendable to a valid row): %d; covered: %d; uncovered: %d" % (t, required, covered, unc))
    verdict = bad_val == 0 and viol == 0 and unc == 0
    print("VERDICT:", "PASS" if verdict else "FAIL")
    sys.exit(0 if verdict else 1)

if __name__ == "__main__":
    if len(sys.argv) != 4: raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]))
