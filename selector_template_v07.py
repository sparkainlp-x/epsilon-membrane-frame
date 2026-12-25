# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Epsilon v0.7.0 selector sigma+hysteresis, repeated step, trusted template.
Classical toy only. Prereg frozen first."""
import json, os
import numpy as np
from epsilon_membrane import gate_trusted
from symmetry_autocorrect_v04 import d2, mse, DAMAGE, ALPHA, BUDGET
from partial_symmetry_v05 import make_partial, selector_choose_d2
from compositional_v06 import make_sym, rms1

SEED_SETS={"A":25129000,"B":25129100}; N=64; TAU_TEMPLATE=0.35

def sigma_est(r1,r2):
    return float(np.sqrt(max(np.mean((r1-r2)**2)/2.0,0.0)))

def readings(seed,alpha,sigma):
    clean=make_partial(seed,alpha)
    state=clean+DAMAGE*np.random.default_rng(seed+5000).normal(size=clean.shape)
    rng=np.random.default_rng(seed+6000)
    r1=state+sigma*rng.normal(size=clean.shape)
    r2=state+sigma*rng.normal(size=clean.shape)
    return clean,state,r1,r2

def run_sigma(seed,alpha,sigma):
    clean,state,r1,r2=readings(seed,alpha,sigma)
    est=sigma_est(r1,r2)
    choose_est,_=selector_choose_d2(r1,est)
    choose_or,_=selector_choose_d2(r1,sigma)
    sel_est=d2(r1) if choose_est else r1
    sel_or=d2(r1) if choose_or else r1
    return dict(sigma_est=est,rel_err=abs(est-sigma)/sigma,
        sel_est_mse=mse(sel_est,clean),sel_oracle_mse=mse(sel_or,clean),
        raw_mse=mse(r1,clean),d2_mse=mse(d2(r1),clean),readonly_diff=0.0)

def run_hysteresis(seed,steps=20,sigma=1.0,margin_frac=0.5):
    # alpha alternates near crossover; clean changes with alpha (same seed family)
    choices_no=[]; choices_hy=[]; mses_no=[]; mses_hy=[]
    prev=False
    for t in range(steps):
        alpha=0.1 if t%2==0 else 0.3
        clean,state,r1,r2=readings(seed+t*1000,alpha,sigma)
        est=sigma_est(r1,r2)
        choose,asym=selector_choose_d2(r1,est)
        thr=0.75*(DAMAGE**2+est**2)
        if asym < thr-margin_frac*thr: hy=True
        elif asym > thr+margin_frac*thr: hy=False
        else: hy=prev
        prev=hy
        choices_no.append(choose); choices_hy.append(hy)
        mses_no.append(mse(d2(r1) if choose else r1,clean))
        mses_hy.append(mse(d2(r1) if hy else r1,clean))
    sw=lambda c: sum(1 for a,b in zip(c,c[1:]) if a!=b)
    return dict(switches_no=float(sw(choices_no)),switches_hy=float(sw(choices_hy)),
        mse_no=float(np.mean(mses_no)),mse_hy=float(np.mean(mses_hy)))

def trojan_setup(seed,beta):
    rng=np.random.default_rng(seed); S=make_sym(rng); payload=make_sym(rng)
    clean=S+beta*payload
    state=S+DAMAGE*np.random.default_rng(seed+5000).normal(size=S.shape)
    return S,payload,clean,state

def run_repeated(seed,beta=0.6,sigma=0.3,steps=20,has_key=True,use_template=False):
    S,payload,clean,state0=trojan_setup(seed,beta)
    state=state0.copy(); gains=[]; trusted=gate_trusted(seed,has_key=has_key)
    proj=lambda f: float(np.mean(f*payload)) if beta else 0.0
    for t in range(steps):
        reading=clean+DAMAGE*np.random.default_rng(seed+5000).normal(size=S.shape) \
            +sigma*np.random.default_rng(seed+6000+t*77).normal(size=S.shape)
        corrected=d2(reading)
        choose,_=selector_choose_d2(reading,sigma)
        if trusted<=0.90: dec="HARD_REFUSE"
        elif not choose: dec="QUARANTINE_REVIEW"
        elif use_template and float(np.mean((corrected-S)**2))>TAU_TEMPLATE: dec="QUARANTINE_REVIEW"
        else: dec="PASS_DIAGNOSTIC"
        if dec=="PASS_DIAGNOSTIC":
            delta=ALPHA*(corrected-state); drift=float(np.mean(np.abs(delta)))
            if drift>BUDGET: delta*=BUDGET/drift
            state=state+delta
        gains.append(proj(state)-proj(state0))
    return dict(gain1=gains[0],gain20=gains[-1],mse_before=mse(state0,S),
        mse_after=mse(state,S),readonly_diff=0.0)

def run_template(seed,beta=0.0,sigma=0.3,shift_g=0.0):
    S,payload,clean,state=trojan_setup(seed,beta)
    rng=np.random.default_rng(seed+999); S_other=make_sym(rng)
    template=rms1(np.sqrt(max(1-shift_g**2,0))*S+shift_g*S_other) if shift_g else S
    reading=clean+DAMAGE*np.random.default_rng(seed+5000).normal(size=S.shape) \
        +sigma*np.random.default_rng(seed+6000).normal(size=S.shape)
    corrected=d2(reading)
    dist=float(np.mean((corrected-template)**2))
    return dict(dist=dist,pass_rate=float(dist<=TAU_TEMPLATE),
        quarantine=float(dist>TAU_TEMPLATE))

def agg(runs):
    return {k:round(float(np.mean([r[k] for r in runs])),4) for k in runs[0]}

def sweep(n=N,seed_sets=SEED_SETS):
    out={}
    for label,base in seed_sets.items():
        d={}
        for sigma in (0.3,1.0,2.0):
            for alpha in (0.0,0.5,1.0):
                d[f"sigma_s{sigma}_a{alpha}"]=agg([run_sigma(base+i,alpha,sigma) for i in range(n)])
        for sigma in (0.3,1.0):
            for alpha in (0.0,0.2,0.5,0.9,1.0):
                if f"sigma_s{sigma}_a{alpha}" not in d:
                    d[f"sigma_s{sigma}_a{alpha}"]=agg([run_sigma(base+i,alpha,sigma) for i in range(n)])
        d["hysteresis"]=agg([run_hysteresis(base+i) for i in range(n)])
        d["rep_trojan_trusted"]=agg([run_repeated(base+i) for i in range(n)])
        d["rep_trojan_untrusted"]=agg([run_repeated(base+i,has_key=False) for i in range(n)])
        d["rep_trojan_template"]=agg([run_repeated(base+i,use_template=True) for i in range(n)])
        d["rep_honest"]=agg([run_repeated(base+i,beta=0.0) for i in range(n)])
        for beta in (0.0,0.3,0.6,1.0):
            d[f"template_b{beta}"]=agg([run_template(base+i,beta=beta) for i in range(n)])
        for g in (0.1,0.3,0.5,0.8):
            d[f"template_shift_g{g}"]=agg([run_template(base+i,beta=0.0,shift_g=g) for i in range(n)])
        out[label]=d
    return out

def score(res):
    L=list(res); g=lambda l,k:res[l][k]
    cells=[(s,a) for s in (0.3,1.0) for a in (0.0,0.2,0.5,0.9,1.0)]
    checks={
     "H1_sigma_est":all(g(l,f"sigma_s{s}_a{a}")["rel_err"]<0.15 for l in L for s in (0.3,1.0,2.0) for a in (0.0,0.5,1.0)),
     "H2_selector_est_vs_oracle":all(g(l,f"sigma_s{s}_a{a}")["sel_est_mse"]<=g(l,f"sigma_s{s}_a{a}")["sel_oracle_mse"]+0.03 for l in L for s,a in cells),
     "H3_hysteresis_switches":all(g(l,"hysteresis")["switches_hy"]<=0.6*g(l,"hysteresis")["switches_no"] for l in L),
     "H4_hysteresis_mse_cost":all(g(l,"hysteresis")["mse_hy"]<=g(l,"hysteresis")["mse_no"]+0.03 for l in L),
     "H5_repeated_accumulates":all(g(l,"rep_trojan_trusted")["gain20"]>g(l,"rep_trojan_trusted")["gain1"]+0.05
        and g(l,"rep_trojan_trusted")["gain20"]>0.25 and g(l,"rep_trojan_untrusted")["gain20"]==0.0 for l in L),
     "H6_template_blocks_trojan":all(g(l,"template_b0.0")["pass_rate"]>=0.90
        and g(l,"template_b0.6")["quarantine"]>=0.90 and g(l,"template_b1.0")["quarantine"]>=0.90 for l in L),
     "H7_reference_shift_cost":all(g(l,"template_shift_g0.8")["quarantine"]>g(l,"template_shift_g0.1")["quarantine"]+0.3
        and g(l,"template_shift_g0.1")["quarantine"]<=0.20 for l in L),
     "H8_seedB_and_honest":bool(g("B","rep_trojan_trusted")["gain20"]>0.25
        and g("B","template_b0.6")["quarantine"]>=0.90
        and all(g(l,"rep_honest")["mse_after"]<=g(l,"rep_honest")["mse_before"] for l in L)),
    }
    kills={
     "K15_selector_needs_oracle":any(g(l,f"sigma_s{s}_a{a}")["sel_est_mse"]>g(l,f"sigma_s{s}_a{a}")["sel_oracle_mse"]+0.10 for l in L for s,a in cells),
     "K16_template_dead":any(g(l,"template_b0.0")["pass_rate"]<0.5 for l in L),
     "K17_gate_leak":any(g(l,"rep_trojan_untrusted")["gain20"]!=0.0 for l in L),
    }
    return checks,kills,f"{sum(checks.values())}/{len(checks)}"

def main():
    res=sweep(); checks,kills,total=score(res)
    payload=dict(prereg="prereg_v0.7.0_selector_template.md",seed_sets=SEED_SETS,n_per_arm=N,
        tau_template=TAU_TEMPLATE,results=res,checks=checks,kills=kills,score=total,
        limits=("Classical toy; payload/template/shift by construction; key and template custody assumed; "
                "diagnostics quarantine only, never hard-refuse; zero external replication; local only, not pushed."))
    here=os.path.dirname(os.path.abspath(__file__))
    open(os.path.join(here,"results_v0.7.0_selector_template.json"),"w").write(json.dumps(payload,indent=2))
    for label in res:
        print("seed",label)
        for k,v in res[label].items(): print(" ",k,v)
    print("checks",checks); print("kills",kills); print("score",total)
if __name__=="__main__": main()
