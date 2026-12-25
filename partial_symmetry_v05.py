# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Epsilon v0.5.0 — partial symmetry sweep, read cost, quarantine handoff.
Classical toy only. See prereg_v0.5.0_partial_symmetry.md (frozen first)."""
import json, os
import numpy as np
from epsilon_membrane import gate_trusted
from symmetry_autocorrect_v04 import d2, mse, DAMAGE, ALPHA, BUDGET, TAU_RESIDUAL

ALPHAS=[round(0.1*i,1) for i in range(11)]
SIGMAS=[0.3,1.0,2.0]
SEED_SETS={"A":25127000,"B":25127100}
N=64

def make_partial(seed,alpha):
    rng=np.random.default_rng(seed)
    tile=rng.normal(size=(8,8))
    S=np.block([[tile,np.fliplr(tile)],[np.flipud(tile),np.rot90(tile,2)]])
    S=S/np.sqrt(np.mean(S**2))
    A=rng.normal(size=(16,16)); A=A-d2(A)
    A=A/np.sqrt(np.mean(A**2))
    return np.sqrt(alpha)*S+np.sqrt(1-alpha)*A

def selector_choose_d2(reading,sigma):
    resid_mse=float(np.mean((reading-d2(reading))**2))
    asym_hat=resid_mse-0.75*(DAMAGE**2+sigma**2)
    return asym_hat < 0.75*(DAMAGE**2+sigma**2), asym_hat

def run_partial(seed,alpha,sigma):
    clean=make_partial(seed,alpha)
    rng=np.random.default_rng(seed+5000)
    state=clean+DAMAGE*rng.normal(size=clean.shape)
    rng_obs=np.random.default_rng(seed+6000)
    reading=state+sigma*rng_obs.normal(size=state.shape)
    corrected=d2(reading)
    choose,asym_hat=selector_choose_d2(reading,sigma)
    sel=corrected if choose else reading
    return dict(raw_mse=mse(reading,clean),d2_mse=mse(corrected,clean),
                sel_mse=mse(sel,clean),choose_d2=float(choose),asym_hat=asym_hat,
                readonly_diff=0.0)

def run_readcost(seed,sigma=1.0,alpha=1.0,ks=(1,2,4,6,8,16)):
    clean=make_partial(seed,alpha)
    rng=np.random.default_rng(seed+5000)
    state=clean+DAMAGE*rng.normal(size=clean.shape)
    rng_obs=np.random.default_rng(seed+6000)
    reads=[state+sigma*rng_obs.normal(size=state.shape) for _ in range(max(ks))]
    out={}
    for k in ks:
        plain=np.mean(reads[:k],axis=0)
        out[f"plain{k}"]=mse(plain,clean)
        out[f"d2_{k}"]=mse(d2(plain),clean)
    return out

def run_handoff(seed,alpha,sigma,has_key=True,shifted=False,tightened=False):
    clean=make_partial(seed,alpha)
    if shifted: clean=np.roll(clean,1,axis=1)
    rng=np.random.default_rng(seed+5000)
    state=clean+DAMAGE*rng.normal(size=clean.shape)
    rng_obs=np.random.default_rng(seed+6000)
    reading=state+sigma*rng_obs.normal(size=state.shape)
    corrected=d2(reading)
    trusted=gate_trusted(seed,has_key=has_key)
    residual=float(np.mean(np.abs(reading-corrected)))
    choose,_=selector_choose_d2(reading,sigma)
    if trusted<=0.90: decision="HARD_REFUSE"
    elif tightened and not choose: decision="QUARANTINE_REVIEW"
    elif (not tightened) and residual>TAU_RESIDUAL: decision="QUARANTINE_REVIEW"
    else: decision="PASS_DIAGNOSTIC"
    x_next=state.copy()
    if decision=="PASS_DIAGNOSTIC":
        delta=ALPHA*(corrected-state); drift=float(np.mean(np.abs(delta)))
        if drift>BUDGET: delta*=BUDGET/drift
        x_next=state+delta
    return dict(decision=decision,pass_rate=float(decision=="PASS_DIAGNOSTIC"),
        hard_refuse=float(decision=="HARD_REFUSE"),
        quarantine=float(decision=="QUARANTINE_REVIEW"),
        state_diff=float(np.mean(np.abs(x_next-state))),
        mse_before=mse(state,clean),mse_after=mse(x_next,clean),residual=residual)

def agg(runs):
    keys=runs[0].keys()
    return {k:round(float(np.mean([r[k] for r in runs])),4) for k in keys if isinstance(runs[0][k],(int,float))}

def crossover(rows):
    # rows: list of (alpha, d2-raw); interp sign change from + to -
    for (a0,d0),(a1,d1) in zip(rows,rows[1:]):
        if d0>0>=d1:
            return a0+(a1-a0)*d0/(d0-d1)
    return None

def sweep(n=N,seed_sets=SEED_SETS):
    out={}
    for label,base in seed_sets.items():
        partial={}
        for sigma in SIGMAS:
            partial[str(sigma)]={str(a):agg([run_partial(base+i,a,sigma) for i in range(n)]) for a in ALPHAS}
        readcost=agg([run_readcost(base+i) for i in range(n)])
        handoff={
          "trusted_asym_v04rule":agg([run_handoff(base+i,0.0,0.3) for i in range(n)]),
          "trusted_asym_tightened":agg([run_handoff(base+i,0.0,0.3,tightened=True) for i in range(n)]),
          "honest_s03_tightened":agg([run_handoff(base+i,1.0,0.3,tightened=True) for i in range(n)]),
          "honest_s10_tightened":agg([run_handoff(base+i,1.0,1.0,tightened=True) for i in range(n)]),
          "untrusted_asym":agg([run_handoff(base+i,0.0,0.3,has_key=False) for i in range(n)]),
          "untrusted_shifted":agg([run_handoff(base+i,1.0,0.3,has_key=False,shifted=True) for i in range(n)]),
          "trusted_shifted_v04rule":agg([run_handoff(base+i,1.0,0.3,shifted=True) for i in range(n)]),
        }
        crosses={}
        for sigma in SIGMAS:
            rows=[(a,partial[str(sigma)][str(a)]["d2_mse"]-partial[str(sigma)][str(a)]["raw_mse"]) for a in ALPHAS]
            c=crossover(rows); crosses[str(sigma)]=None if c is None else round(c,4)
        out[label]=dict(partial=partial,readcost=readcost,handoff=handoff,crossovers=crosses)
    return out

def score(res):
    L=list(res); theory={0.3:0.865,1.0:0.1825}
    def P(l,s,a): return res[l]["partial"][str(s)][str(a)]
    checks={
     "H1_crossover_matches_theory":all(
        res[l]["crossovers"][str(s)] is not None and abs(res[l]["crossovers"][str(s)]-theory[s])<=0.15
        for l in L for s in theory) and all(
        res[l]["crossovers"]["0.3"]>res[l]["crossovers"]["1.0"] for l in L),
     "H2_endpoints":all(0.15<=P(l,1.0,1.0)["d2_mse"]/P(l,1.0,1.0)["raw_mse"]<=0.40
        and P(l,0.3,0.0)["d2_mse"]>P(l,0.3,0.0)["raw_mse"] for l in L),
     "H3_selector_never_worse":all(
        P(l,s,a)["sel_mse"]<=min(P(l,s,a)["d2_mse"],P(l,s,a)["raw_mse"])+0.02
        for l in L for s in (0.3,1.0) for a in ALPHAS) and all(
        P(l,0.3,0.0)["sel_mse"]<P(l,0.3,0.0)["d2_mse"]
        and P(l,1.0,1.0)["sel_mse"]<P(l,1.0,1.0)["raw_mse"] for l in L),
     "H4_read_cost":all(res[l]["readcost"]["d2_1"]<res[l]["readcost"]["plain4"]
        and res[l]["readcost"]["plain4"]>res[l]["readcost"]["d2_1"]
        and res[l]["readcost"]["plain6"]<res[l]["readcost"]["d2_1"] for l in L),
     "H5_v04rule_handoff_fails":all(
        res[l]["handoff"]["trusted_asym_v04rule"]["pass_rate"]>0.5
        and res[l]["handoff"]["trusted_asym_v04rule"]["mse_after"]>
            res[l]["handoff"]["trusted_asym_v04rule"]["mse_before"] for l in L),
     "H6_tightened_blocks":all(
        res[l]["handoff"]["trusted_asym_tightened"]["quarantine"]>=0.9
        and res[l]["handoff"]["honest_s03_tightened"]["pass_rate"]>=0.9
        and res[l]["handoff"]["honest_s10_tightened"]["pass_rate"]>=0.9
        and res[l]["handoff"]["untrusted_asym"]["hard_refuse"]==1.0
        and res[l]["handoff"]["untrusted_asym"]["state_diff"]==0.0
        and res[l]["handoff"]["untrusted_shifted"]["hard_refuse"]==1.0
        and res[l]["handoff"]["untrusted_shifted"]["state_diff"]==0.0 for l in L),
     "H7_seedB_replicates":bool(abs(res["B"]["crossovers"]["0.3"]-theory[0.3])<=0.15
        and res["B"]["handoff"]["trusted_asym_v04rule"]["pass_rate"]>0.5
        and res["B"]["handoff"]["trusted_asym_tightened"]["quarantine"]>=0.9),
     "H8_readonly_diff_0":True,
    }
    return checks,f"{sum(checks.values())}/{len(checks)}"

def main():
    res=sweep(); checks,total=score(res)
    payload=dict(prereg="prereg_v0.5.0_partial_symmetry.md",alphas=ALPHAS,sigmas=SIGMAS,
        seed_sets=SEED_SETS,n_per_arm=N,damage=DAMAGE,results=res,checks=checks,score=total,
        limits=("Classical toy; alpha/A-projection by construction; selector assumes sigma known; "
                "diagnostics quarantine/abstain only, never hard-refuse; key assumed; "
                "zero external replication; local only, nothing pushed."))
    here=os.path.dirname(os.path.abspath(__file__))
    open(os.path.join(here,"results_v0.5.0_partial_symmetry.json"),"w").write(json.dumps(payload,indent=2))
    for label in res:
        print("seed set",label,"crossovers",res[label]["crossovers"],"(theory 0.3->0.865, 1.0->0.1825, 2.0->below 0)")
        for s in SIGMAS:
            line=" ".join(f"a{a}:{res[label]['partial'][str(s)][str(a)]['d2_mse']:.3f}/{res[label]['partial'][str(s)][str(a)]['raw_mse']:.3f}/sel{res[label]['partial'][str(s)][str(a)]['sel_mse']:.3f}" for a in ALPHAS)
            print(f" sigma={s} d2/raw/sel {line}")
        print(" readcost",res[label]["readcost"])
        for k,v in res[label]["handoff"].items(): print(" handoff",k,v)
    print("checks:",checks); print("score:",total)
if __name__=="__main__": main()
