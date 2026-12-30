# Exploratory headroom pilot: Volt/VAR when communication is lost (2026-12-30)

**Status: exploratory, outside the C-O2R plan, no claim rests on it.** Standalone scripts, own seeds (777), physical metrics
(feeder losses, share of snapshots with a voltage outside 0.95-1.05 p.u.), AC power flow, `case33bw`, base plus the five
tie-switch configurations, 300 held-out random snapshots per configuration, one training sample of 100 per configuration,
no confidence intervals. The optimum is a local search with a soft voltage penalty. It ran before the freeze and shows a
tuned droop on `case33bw`; **the plan must disclose this before the freeze** (different rule, tuning, metric and seeds from B1).
Arms: none (unity power factor), default 1547-type curve, tuned droop (3 shared parameters), fixed_rule (local rule in own
voltage and PV power, 18 trained parameters), hold (last central command), hybrid (hold plus trained local correction).
The tuned droop has far fewer parameters than fixed_rule; a droop tuned per inverter is still to be compared.

```
PV 1.0 age 15 min  arm | loss kW | bus-viol % | any-viol % | J | worst 103
none            34.6    1.72    7.61     68.4  0.0267
default         30.7    0.16    1.17     32.7  0.0245
tuned_droop     24.5    0.02    0.17     25.5  0.0237
fixed_rule      21.7    0.06    0.44     24.3  0.0298
hold            21.3    0.10    0.78     24.8  0.0287
hybrid          21.4    0.06    0.61     23.0  0.0258
optimum         21.2    0.04    0.83     21.6  0.0187
```

```
PV 1.0 age 60 min  arm | loss kW | bus-viol % | any-viol % | J | worst 100
none            34.6    1.72    7.61     68.4  0.0267
default         30.7    0.16    1.17     32.7  0.0245
tuned_droop     24.5    0.02    0.17     25.5  0.0237
fixed_rule      21.7    0.06    0.44     24.3  0.0298
hold            21.5    0.14    1.00     26.4  0.0316
hybrid          21.7    0.08    0.72     23.8  0.0290
optimum         21.2    0.04    0.83     21.6  0.0187
```

```
PV 1.5 age 15 min  arm | loss kW | bus-viol % | any-viol % | J | worst 113
none            41.3    2.18   10.50    159.3  0.0749
default         38.3    0.21    1.33     62.5  0.0691
tuned_droop     34.9    0.09    0.56     51.0  0.0652
fixed_rule      33.4    0.12    0.61     50.2  0.0669
hold            29.2    0.61    4.00     71.3  0.0641
hybrid          29.3    0.44    3.44     58.6  0.0642
optimum         28.6    0.32    5.78     42.5  0.0641
```

```
PV 1.5 age 60 min  arm | loss kW | bus-viol % | any-viol % | J | worst 123
none            41.3    2.18   10.50    159.3  0.0749
default         38.3    0.21    1.33     62.5  0.0691
tuned_droop     34.9    0.09    0.56     51.0  0.0652
fixed_rule      33.4    0.12    0.61     50.2  0.0669
hold            29.3    0.74    4.56     84.8  0.0736
hybrid          30.7    0.41    3.11     56.8  0.0708
optimum         28.6    0.32    5.78     42.5  0.0641
```
