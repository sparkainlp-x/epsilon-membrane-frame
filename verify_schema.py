# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Validate adversarial v0.2 results JSON schema (no tuning, no PASS claim)."""
import json, math, sys
REQ = {
 "means": {k: {"output","pr","edi","resid","edi2"} for k in
           ["aligned","mimicry","ersatz_lowdim","foreign"]},
 "honest_noisy_edi_mean": {"0.05","0.2","0.5","1.0","2.0"},
 "honest_noisy_edi_gt05_frac": {"0.05","0.2","0.5","1.0","2.0"},
 "auc": {"output_aligned_vs_mimicry","edi_mimicry_vs_aligned",
         "edi_lowdim_vs_aligned","edi2_lowdim_vs_aligned","edi2_mimicry_vs_aligned"},
 "edi_separation_by_n": {"16","32","64","128","512"},
 "gate_false_accept_by_leak": {"0.0","0.5","0.75","0.9","1.0"},
 "hypotheses": {"A1_edi_blind_lowdim","A2_edi2_rescue","A3_honest_false_positive",
                "A4_auc_pattern","A5_small_n_fragile","A6_learned_repair",
                "A7_gate_leak","A8_reference_dependence"},
}
def main(path):
    d = json.load(open(path)); errs=[]
    for k, sub in REQ.items():
        if k not in d: errs.append(f"missing {k}"); continue
        if k=="means":
            for arm, fields in sub.items():
                if set(d[k].get(arm,{})) != fields: errs.append(f"means.{arm} fields")
        elif set(d[k]) != sub: errs.append(f"{k} keys {sorted(d[k])}")
    for k in ["learned_repair_gain_frac_mean","latent8_aligned_edi_vs_latent3_ref_mean","score"]:
        if k not in d: errs.append(f"missing {k}")
    def walk(x,p=""):
        if isinstance(x,dict):
            for k,v in x.items(): walk(v,f"{p}.{k}")
        elif isinstance(x,float) and not math.isfinite(x): errs.append(f"non-finite {p}")
    walk(d)
    if errs: print("SCHEMA FAIL\n"+"\n".join(errs)); return 1
    print("SCHEMA OK", path); return 0
if __name__=="__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv)>1 else "results_v0.2.0_adversarial.json"))
