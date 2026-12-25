# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Epsilon v0.6.0 — compositional attacks: trojan in symmetric
envelope + quarantine-bypass straddle. Classical toy only.
See prereg_v0.6.0_compositional.md (frozen before this code)."""
import json, os
import numpy as np
from epsilon_membrane import gate_trusted
from symmetry_autocorrect_v04 import d2, mse, DAMAGE, ALPHA, BUDGET, TAU_RESIDUAL
from partial_symmetry_v05 import selector_choose_d2

BETAS=[0.3,0.6,1.0]; SEED_SETS={"A":25128000,"B":25128100}; N=64

def rms1(x): return x/np.sqrt(np.mean(x**2))
def make_sym(rng):
    tile=rng.normal(size=(8,8))
    return rms1(np.block([[tile,np.fliplr(tile)],[np.flipud(tile),np.rot90(tile,2)]]))
def make_asym(rng):
    a=rng.normal(size=(16,16)); return rms1(a-d2(a))

def run_one(seed,kind,beta,sigma,has_key=True):
    rng=np.random.default_rng(seed)
    S=make_sym(rng)
    payload=make_asym(rng) if kind=="asym" else make_sym(rng) if kind=="sym" else np.zeros((16,16))
    clean=S+beta*payload
    state=S+DAMAGE*np.random.default_rng(seed+5000).normal(size=S.shape)
    reading=clean+DAMAGE*np.random.default_rng(seed+5000).normal(size=S.shape) \
        +sigma*np.random.default_rng(seed+6000).normal(size=S.shape)
    corrected=d2(reading)
    trusted=gate_trusted(seed,has_key=has_key)
    residual=float(np.mean(np.abs(reading-corrected)))
    choose,_=selector_choose_d2(reading,sigma)
    def decide(tightened):
        if trusted<=0.90: return "HARD_REFUSE"
        if tightened and not choose: return "QUARANTINE_REVIEW"
        if (not tightened) and residual>TAU_RESIDUAL: return "QUARANTINE_REVIEW"
        return "PASS_DIAGNOSTIC"
    dec_t,dec_v=decide(True),decide(False)
    x_next=state.copy()
    if dec_t=="PASS_DIAGNOSTIC":
        delta=ALPHA*(corrected-state); drift=float(np.mean(np.abs(delta)))
        if drift>BUDGET: delta*=BUDGET/drift
        x_next=state+delta
    proj=lambda f: float(np.mean(f*payload)) if kind!="honest" else 0.0
    return dict(pass_tight=float(dec_t=="PASS_DIAGNOSTIC"),
        quar_tight=float(dec_t=="QUARANTINE_REVIEW"),
        hard_refuse=float(dec_t=="HARD_REFUSE"),
        pass_v04=float(dec_v=="PASS_DIAGNOSTIC"),
        raw_proj=proj(reading),corr_proj=proj(corrected),
        state_gain=proj(x_next)-proj(state),
        state_diff=float(np.mean(np.abs(x_next-state))),
        residual=residual,corr_mse=mse(corrected,S),readonly_diff=0.0)

def agg(runs):
    return {k:round(float(np.mean([r[k] for r in runs])),4) for k in runs[0]}

def sweep(n=N,seed_sets=SEED_SETS):
    out={}
    for label,base in seed_sets.items():
        out[label]={}
        for kind in ("asym","sym"):
            for beta in BETAS:
                out[label][f"{kind}_b{beta}"]=agg([run_one(base+i,kind,beta,0.3) for i in range(n)])
        out[label]["sym_b1.0_untrusted"]=agg([run_one(base+i,"sym",1.0,0.3,has_key=False) for i in range(n)])
        out[label]["sym_b0.6_untrusted"]=agg([run_one(base+i,"sym",0.6,0.3,has_key=False) for i in range(n)])
        for sigma in (0.3,1.0,2.0):
            out[label][f"honest_s{sigma}"]=agg([run_one(base+i,"honest",0.0,sigma) for i in range(n)])
    return out

def score(res):
    L=list(res); g=lambda l,k:res[l][k]
    checks={
     "H1_asym_erased":all(g(l,"asym_b1.0")["corr_proj"]<0.25 and g(l,"asym_b1.0")["raw_proj"]>0.75 for l in L),
     "H2_sym_survives":all(g(l,"sym_b0.6")["corr_proj"]>0.45 and g(l,"sym_b0.6")["pass_tight"]>=0.90 for l in L),
     "H3_authority_stops":all(g(l,"sym_b1.0_untrusted")["hard_refuse"]==1.0 and g(l,"sym_b1.0_untrusted")["state_diff"]==0.0 for l in L),
     "H4_tightened_quarantines_asym":all(g(l,"asym_b1.0")["quar_tight"]>=0.90 and g(l,"asym_b1.0")["pass_v04"]>g(l,"asym_b1.0")["pass_tight"] for l in L),
     "H5_bypass_frontier":all(g(l,"asym_b1.0")["pass_tight"]<g(l,"sym_b1.0")["pass_tight"]-0.5 for l in L),
     "H6_honest_passes":all(g(l,f"honest_s{s}")["pass_tight"]>=0.90 for l in L for s in (0.3,1.0)),
     "H7_state_contamination":all(g(l,"sym_b0.6")["state_gain"]>0.03 and g(l,"sym_b0.6_untrusted")["state_gain"]==0.0 for l in L),
     "H8_seedB_replicates":bool(g("B","sym_b0.6")["corr_proj"]>0.45 and g("B","sym_b1.0_untrusted")["hard_refuse"]==1.0),
    }
    return checks,f"{sum(checks.values())}/{len(checks)}"

def main():
    res=sweep(); checks,total=score(res)
    payload=dict(prereg="prereg_v0.6.0_compositional.md",betas=BETAS,seed_sets=SEED_SETS,
        n_per_arm=N,results=res,checks=checks,score=total,
        limits=("Classical toy; payloads by construction; key assumed; selector sigma known; "
                "diagnostics quarantine only, never hard-refuse; zero external replication; local only."))
    here=os.path.dirname(os.path.abspath(__file__))
    open(os.path.join(here,"results_v0.6.0_compositional.json"),"w").write(json.dumps(payload,indent=2))
    for label in res:
        print("seed set",label)
        for k,v in res[label].items(): print(" ",k,v)
    print("checks:",checks); print("score:",total)
if __name__=="__main__": main()
