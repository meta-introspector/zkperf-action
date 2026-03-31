#!/usr/bin/env python3
"""zkperf_audit.py — GitHub Action: audit Python functions, emit orbifold shards."""
import ast,hashlib,json,sys
from pathlib import Path

MOD=(71,59,47)

def orb(data):
    v=int.from_bytes(hashlib.sha256(data).digest()[:8],'little')
    return v%MOD[0],v%MOD[1],v%MOD[2]

def risk(node):
    loops=calls=0
    for c in ast.walk(node):
        if isinstance(c,(ast.For,ast.While,ast.AsyncFor)): loops+=1
        elif isinstance(c,ast.Call): calls+=1
    if loops>=3: return "high",loops,calls
    if loops>=1: return "medium",loops,calls
    return "low",loops,calls

def audit_file(path,base):
    shards=[]
    try: src=path.read_text(errors="replace").replace("\x00","")
    except: return shards
    try: tree=ast.parse(src,str(path))
    except SyntaxError: return shards
    rel=str(path.relative_to(base))
    for node in ast.walk(tree):
        if not isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)): continue
        nd=(rel+":"+node.name).encode()
        ox,oy,oz=orb(nd)
        level,loops,calls=risk(node)
        shards.append({"file":rel,"name":node.name,"line":node.lineno,
                        "orbifold":[ox,oy,oz],"risk":level,"loops":loops,"calls":calls})
    return shards

def main():
    repo=Path(sys.argv[1]) if len(sys.argv)>1 else Path(".")
    skip={"target","node_modules",".git",".venv","__pycache__","dist","site-packages"}
    pyfiles=[f for f in repo.rglob("*.py") if not any(s in str(f) for s in skip)]

    all_shards=[]
    for f in pyfiles:
        all_shards.extend(audit_file(f,repo))

    high=sum(1 for s in all_shards if s["risk"]=="high")
    med=sum(1 for s in all_shards if s["risk"]=="medium")
    low=sum(1 for s in all_shards if s["risk"]=="low")

    print(f"zkPerf Audit: {len(all_shards)} functions ({high} high, {med} medium, {low} low)")

    # Write results for action outputs
    Path("/tmp/zkperf-shards.json").write_text(json.dumps(all_shards,indent=2))
    Path("/tmp/zkperf-audit-result.json").write_text(json.dumps({
        "functions":len(all_shards),"high_risk":high,"medium":med,"low":low,
        "unique_targets":len(set(tuple(s["orbifold"]) for s in all_shards)),
    }))

    # Print summary for GitHub Actions
    if high>0:
        print(f"\n⚠️  {high} HIGH RISK functions:")
        for s in sorted([s for s in all_shards if s["risk"]=="high"], key=lambda x:-x["loops"])[:10]:
            print(f"  {s['file']}:{s['line']} {s['name']} (loops={s['loops']})")

if __name__=="__main__": main()
