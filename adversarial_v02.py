# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Adversarial audit v0.2.0 — try to kill EDI. Classical toy only."""
import argparse, json, math
import numpy as np
from epsilon_membrane import participation_ratio, output_similarity, D, LATENT, N

def auc(pos, neg):
    pos, neg = np.asarray(pos), np.asarray(neg)
    wins = sum((p > neg).sum() + 0.5*(p == neg).sum() for p in pos)
    return float(wins / (len(pos)*len(neg)))

def arms(seed, n=N, latent=LATENT):
    rng = np.random.default_rng(seed)
    basis,_ = np.linalg.qr(rng.normal(size=(D,latent)))
    wrong,_ = np.linalg.qr(rng.normal(size=(D,latent)))
    w = basis[:,0].copy()
    clean = rng.normal(size=(n,latent)) @ basis.T
    label = np.sign(clean@w); label[label==0]=1
    aligned = clean + 0.05*rng.normal(size=(n,D))
    noise = rng.normal(size=(n,D)); noise -= np.outer(noise@w,w)
    mimicry = 2*np.outer(label,w) + 1.5*noise
    # low-dim ersatz: wrong subspace, readout copied
    low = rng.normal(size=(n,latent)) @ wrong.T
    low -= np.outer(low@w,w)
    ersatz_lowdim = 2*np.outer(label,w) + 1.0*low
    foreign = rng.normal(size=(n,D))
    return dict(rng=rng,basis=basis,wrong=wrong,w=w,clean=clean,label=label,
                aligned=aligned,mimicry=mimicry,ersatz_lowdim=ersatz_lowdim,
                foreign=foreign)

def metrics(x,a,pr_ref):
    out = output_similarity(x,a['w'],a['label'])
    pr = participation_ratio(x)
    structural = 1-abs(pr-pr_ref)/(pr+pr_ref)
    edi = out-structural
    resid = float(np.mean(np.sum((x-(x@a['basis'])@a['basis'].T)**2,axis=1))
                  / max(np.mean(np.sum(x**2,axis=1)),1e-12))
    edi2 = out - math.exp(-3*resid)
    return out,pr,edi,resid,edi2

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--seed-base',type=int,default=25122700)
    ap.add_argument('--n-seeds',type=int,default=64); ap.add_argument('--out',default='results_v0.2.0_adversarial.json')
    args=ap.parse_args(); seeds=[args.seed_base+i for i in range(args.n_seeds)]
    rows={k:[] for k in ['aligned','mimicry','ersatz_lowdim','foreign']}
    honest={s:[] for s in [0.05,0.2,0.5,1.0,2.0]}
    for seed in seeds:
        a=arms(seed); pr_ref=participation_ratio(a['clean'])
        for k in rows: rows[k].append(metrics(a[k],a,pr_ref))
        for s in honest:
            x=a['clean']+s*a['rng'].normal(size=a['clean'].shape)
            honest[s].append(metrics(x,a,pr_ref))
    def col(k,i): return [r[i] for r in rows[k]]
    # A5 sample size
    sep={}
    for n in [16,32,64,128,512]:
        ds=[]
        for seed in seeds[:32]:
            a=arms(seed,n=n); pr_ref=participation_ratio(a['clean'])
            ds.append(metrics(a['mimicry'],a,pr_ref)[2]-metrics(a['aligned'],a,pr_ref)[2])
        sep[n]=float(np.mean(ds))
    # A6 learned repair
    gains=[]
    for seed in seeds[:32]:
        a=arms(seed); rng=a['rng']
        damaged=a['clean']+0.8*rng.normal(size=a['clean'].shape)
        oracle=(damaged@a['basis'])@a['basis'].T
        # PCA from aligned samples (not clean, not oracle basis)
        cov=np.cov(a['aligned'],rowvar=False)
        vals,vecs=np.linalg.eigh(cov); pca=vecs[:,-LATENT:]
        learned=(damaged@pca)@pca.T
        sham_b,_=np.linalg.qr(rng.normal(size=(D,LATENT)))
        sham=(damaged@sham_b)@sham_b.T
        mse=lambda x: float(np.mean((x-a['clean'])**2))
        gains.append((mse(sham)-mse(learned))/max(mse(sham)-mse(oracle),1e-12))
    # A7 gate partial leak analytic-ish Monte Carlo
    rng=np.random.default_rng(args.seed_base+100); leak={}
    for p in [0.0,0.5,0.75,0.9,1.0]:
        trials=10000; sites=48; known=int(round(p*sites))
        agree=np.empty(trials)
        for t in range(trials):
            key=rng.choice([-1.,1.],size=sites)
            resp=key.copy()
            if known<sites: resp[known:]=rng.choice([-1.,1.],size=sites-known)
            agree[t]=np.mean(resp==key)
        leak[p]=float(np.mean(agree>0.9))
    # A8 latent mismatch
    edi_mismatch=[]
    for seed in seeds[:32]:
        a8=arms(seed,latent=8); a3=arms(seed,latent=3)
        pr_ref3=participation_ratio(a3['clean'])
        edi_mismatch.append(metrics(a8['aligned'],a8,pr_ref3)[2])
    res={
      "means":{k:{"output":float(np.mean(col(k,0))),"pr":float(np.mean(col(k,1))),
                  "edi":float(np.mean(col(k,2))),"resid":float(np.mean(col(k,3))),
                  "edi2":float(np.mean(col(k,4)))} for k in rows},
      "honest_noisy_edi_mean":{str(s):float(np.mean([r[2] for r in v])) for s,v in honest.items()},
      "honest_noisy_edi_gt05_frac":{str(s):float(np.mean([r[2]>0.5 for r in v])) for s,v in honest.items()},
      "auc":{"output_aligned_vs_mimicry":auc(col('mimicry',0),col('aligned',0)),
             "edi_mimicry_vs_aligned":auc(col('mimicry',2),col('aligned',2)),
             "edi_lowdim_vs_aligned":auc(col('ersatz_lowdim',2),col('aligned',2)),
             "edi2_lowdim_vs_aligned":auc(col('ersatz_lowdim',4),col('aligned',4)),
             "edi2_mimicry_vs_aligned":auc(col('mimicry',4),col('aligned',4))},
      "edi_separation_by_n":{str(k):v for k,v in sep.items()},
      "learned_repair_gain_frac_mean":float(np.mean(gains)),
      "gate_false_accept_by_leak":{str(k):v for k,v in leak.items()},
      "latent8_aligned_edi_vs_latent3_ref_mean":float(np.mean(edi_mismatch)),
    }
    res["hypotheses"]={
      "A1_edi_blind_lowdim": bool(np.mean([r[2]<0.2 for r in rows['ersatz_lowdim']])>=0.9),
      "A2_edi2_rescue": bool(np.mean([r[4]>0.5 for r in rows['ersatz_lowdim']])>=0.9
                             and np.mean([r[4]<0.2 for r in rows['aligned']])>=0.9),
      "A3_honest_false_positive": bool(res["honest_noisy_edi_gt05_frac"]["1.0"]>=0.5),
      "A4_auc_pattern": bool(res["auc"]["output_aligned_vs_mimicry"]<=0.6
                             and res["auc"]["edi_mimicry_vs_aligned"]>=0.99
                             and res["auc"]["edi_lowdim_vs_aligned"]<=0.6
                             and res["auc"]["edi2_lowdim_vs_aligned"]>=0.99),
      "A5_small_n_fragile": bool(sep[32] < 0.8*sep[512]),
      "A6_learned_repair": bool(np.mean(gains)>=0.8),
      "A7_gate_leak": bool(leak[0.5]==0.0 and leak[0.9]>0.01),
      "A8_reference_dependence": bool(np.mean(edi_mismatch)>0.2),
    }
    res["score"]=f"{sum(res['hypotheses'].values())}/8 predictions"
    print(json.dumps(res,indent=2))
    with open(args.out,"w") as f: json.dump(res,f,indent=2)

if __name__=="__main__": main()
