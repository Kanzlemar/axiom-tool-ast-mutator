#!/usr/bin/env python3
import argparse, ast, json, os, subprocess, sys, tempfile

class SingleOpMutator(ast.NodeTransformer):
    def __init__(self, target_hit: int):
        self.target_hit = int(target_hit)
        self.seen = 0
        self.mutated = False
        self.desc = ""
    def visit_Compare(self, node):
        self.generic_visit(node)
        if self.mutated or not node.ops:
            return node
        swap = {ast.GtE: (ast.Gt, ">= to >"), ast.LtE: (ast.Lt, "<= to <"), ast.Gt: (ast.GtE, "> to >="), ast.Lt: (ast.LtE, "< to <="), ast.Eq: (ast.NotEq, "== to !="), ast.NotEq: (ast.Eq, "!= to ==")}
        for cls_k, (rep_cls, label) in swap.items():
            if isinstance(node.ops[0], cls_k):
                if self.seen == self.target_hit:
                    node.ops[0] = rep_cls()
                    self.mutated = True
                    self.desc = f"operator flip ({label})"
                self.seen += 1
                break
        return node
    def visit_BoolOp(self, node):
        self.generic_visit(node)
        if self.mutated:
            return node
        if isinstance(node.op, ast.And):
            if self.seen == self.target_hit:
                node.op = ast.Or()
                self.mutated = True
                self.desc = "boolean flip (and to or)"
            self.seen += 1
        elif isinstance(node.op, ast.Or):
            if self.seen == self.target_hit:
                node.op = ast.And()
                self.mutated = True
                self.desc = "boolean flip (or to and)"
            self.seen += 1
        return node

def run_pair(mod_name: str, code_src: str, test_src: str) -> bool:
    with tempfile.TemporaryDirectory() as td:
        open(os.path.join(td, mod_name + ".py"), "w").write(code_src)
        tp = os.path.join(td, "run_tests.py")
        open(tp, "w").write(test_src)
        p = subprocess.run([sys.executable, tp], cwd=td, capture_output=True, timeout=10)
        return p.returncode == 0

def audit(code_src: str, test_src: str, mod_name: str = "subject_mod", max_mutants: int = 20) -> dict:
    if not run_pair(mod_name, code_src, test_src):
        return {"ok": False, "error": "baseline_tests_failed"}
    killed, surviving = [], []
    for i in range(max_mutants):
        tree = ast.parse(code_src)
        mut = SingleOpMutator(i)
        nt = mut.visit(tree)
        if not mut.mutated:
            break
        ast.fix_missing_locations(nt)
        mc = ast.unparse(nt)
        if mc.strip() == code_src.strip():
            continue
        if run_pair(mod_name, mc, test_src):
            surviving.append({"index": i, "mutation": mut.desc})
        else:
            killed.append({"index": i, "mutation": mut.desc})
    tot = len(killed) + len(surviving)
    score = round((len(killed) / tot) * 100.0, 2) if tot else 100.0
    return {"ok": True, "total_mutants": tot, "killed": len(killed), "surviving": surviving, "mutation_score_pct": score}

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Zero-dependency Python AST mutation tester")
    ap.add_argument("--code", required=True)
    ap.add_argument("--tests", required=True)
    ap.add_argument("--min-score", type=float, default=0.0)
    args = ap.parse_args()
    mod = os.path.splitext(os.path.basename(args.code))[0]
    res = audit(open(args.code).read(), open(args.tests).read(), mod_name=mod)
    print(json.dumps(res, indent=2))
    sys.exit(0 if res.get("ok") and res.get("mutation_score_pct", 0) >= args.min_score else 1)
