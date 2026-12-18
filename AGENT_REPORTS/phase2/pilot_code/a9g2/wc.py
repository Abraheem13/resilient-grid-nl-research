import re
T={
'T1':'Benchmarking Adaptive Sensitivity Estimation for Certified Volt/VAR Control in Inverter-Dominated Distribution Networks under Recurring Regimes',
'T2':'An Evaluation Protocol for Continual Sensitivity Learning in Safe Volt/VAR Control of DER-Rich Distribution Networks with Recurring Operating Regimes',
'T3':'Safe Adaptive Voltage Regulation in Inverter-Dominated Distribution Feeders: A Matched-Budget Benchmark of Sensitivity Estimators under Recurring Regimes',
'T4':'Does Remembering Recurring Regimes Help Certified Volt/VAR Control? Benchmarking Adaptive Sensitivity Estimation in Inverter-Dominated Distribution Networks',
'T5':'Hybrid Physics-Data Sensitivity Estimation for Certified Volt/VAR Feedback Optimization in Inverter-Dominated Distribution Networks: An Evaluation under Recurring Regimes',
'T6':'Online Feedback Optimization with Learned Voltage Sensitivities: A Safety-Constrained Volt/VAR Benchmark for DER-Rich Distribution Feeders under Recurring Regimes',
'T7':'Continual Learning of Voltage Sensitivities under a Learner-Independent Safety Certificate: A Volt/VAR Benchmark for Inverter-Dominated Distribution Networks with Recurring Regimes',
'T1-R':'Benchmarking Adaptive Sensitivity Estimation for Certified Volt/VAR Control in Inverter-Dominated Distribution Networks under Recurring Regimes and Post-Event Reconfiguration',
'T2-R':'A Resilience-Oriented Evaluation Protocol for Continual Sensitivity Learning in Safe Volt/VAR Control of DER-Rich Distribution Networks under Recurring and Reconfiguration Regimes',
'T3-R':'Safe Adaptive Voltage Regulation in Inverter-Dominated Distribution Feeders after Reconfiguration and Restoration: A Matched-Budget Benchmark under Recurring Regimes',
'T4-R':'Does Remembering Recurring Regimes Help Certified Volt/VAR Control after Network Reconfiguration? Benchmarking Adaptive Sensitivity Estimation in Inverter-Dominated Distribution Networks',
'T6-R':'Online Feedback Optimization with Learned Voltage Sensitivities: A Safety-Constrained Volt/VAR Benchmark for DER-Rich Distribution Feeders under Recurring and Restoration Regimes',
# A9 proposals
'P1':'Benchmarking Adaptive Voltage-Sensitivity Estimation for Certified Volt/VAR Control in Inverter-Dominated Distribution Networks under Recurring Operating Regimes',
'P1-R':'Benchmarking Adaptive Voltage-Sensitivity Estimation for Certified Volt/VAR Control in Inverter-Dominated Distribution Networks under Recurring and Post-Fault Reconfiguration Regimes',
'P1-R2':'Benchmarking Adaptive Sensitivity Estimation for Certified Volt/VAR Control in Inverter-Dominated Distribution Networks under Recurring, Reconfiguration and Restoration Regimes',
'P3':'Certified Volt/VAR Control in Inverter-Dominated Distribution Feeders: A Matched-Budget Benchmark of Adaptive Sensitivity Estimators under Recurring Regimes',
'P3-R':'Certified Volt/VAR Control in Inverter-Dominated Distribution Feeders: A Matched-Budget Benchmark of Adaptive Sensitivity Estimators under Recurring and Post-Fault Regimes',
'P2':'Benchmarking Adaptive Sensitivity Estimation for Certified Volt/VAR Control in PV-Rich Distribution Networks under Recurring Operating Regimes',
}
for k,t in T.items():
    a=len(t.split()); b=len(re.split(r'[\s\-/]+',t)); print(f'{k:6s} words(hyphen=1)={a:2d} words(split -,/)={b:2d} chars={len(t):3d}')
