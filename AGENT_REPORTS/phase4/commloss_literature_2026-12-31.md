# Literature check of Part 2, 2026-12-31

Made by an AI agent; not reviewed by a human expert. Sources used: OpenAlex (title and abstract searches, six groups after
the strings of `docs/PAPER_CONCEPT.md` §9: A 38 hits, B 8, C 5, D 14, E 25, F 60), Crossref and arXiv for the records,
OpenAlex forward citations of two papers. **Not searched: IEEE Xplore, Scopus, Google Scholar.** A statement "not found"
below refers to these searches only.

## Closest papers

| Paper | Read | What it does | What it leaves open for us |
|---|---|---|---|
| Liu, Lu, Yang, Fu, Wang, "Differentiated local controls for distributed generators in active distribution networks considering cyber failures", IJEPES 135 (2022) 107569, 10.1016/j.ijepes.2021.107569 | Abstract, introduction, section snippets, conclusion snippet (publisher's preview, text supplied by the user on 2027-01-01). Not the full text | **Closest paper found.** Output limits that differ by generator, optimised offline over cyber-failure scenarios (bi-level, interval power flow) to reduce voltage deviation and overcurrent; a generator switches to them as soon as it loses its link | In the parts read: no use of the last command, of its age or of local drift; limits on output, not a volt/var rule; no comparison with holding the command or with fitted time-outs; no stability statement |
| Liu, Wang, Shi, Wan, Fu, "Optimization of decentralized control strategies of distributed resources under cyber failures in flexible distribution network", IJEPES 142 (2022) 108320, 10.1016/j.ijepes.2022.108320 | As above (preview only) | Extends the paper above to flexible switches between feeders; bi-level optimisation (particle swarm, second-order cone) of decentralised strategies against voltage deviation and load shedding; three 33-bus systems | As above |
| Yang, Sun, Wu, Zhao, Liu, Chen, Li, "Outage-Tolerance Time Under DER Communication Loss", arXiv 2612.10661 (7 Dec 2026) | Parts of the full text | How long the remaining resources can avoid violations after communication is lost; disconnected units follow preset modes (full output, hold last command, default limit) | It takes the fallback modes as given; in the parts read it does not fit or compare local rules, nor use the age of the command |
| Tadese et al., "Fallback-aware budgeted-robust MPC ...", Zenodo 10.5281/zenodo.24414070 (2026) | Abstract | Model predictive control that anticipates a denied command channel; compares outage, hold and revert | Changes the central controller, not the local rule |
| Liu, Shi, Zhu, "Hybrid Voltage Control in Distribution Networks Under Limited Communication Rates", IEEE TSG 10(3) (2019) 2416-2427, 10.1109/tsg.2018.2797692 | Abstract | Distributed scheme that becomes a local rule when links fail | No central command that ages |
| Zhang, Xu, "Hierarchically-Coordinated Voltage/VAR Control ...", IEEE TSG 11(4) (2020) 2942-2953, 10.1109/tsg.2020.2968394 | Abstract | Set-points and local droop optimised together; close to `setpoint_droop` | Command assumed to arrive |
| Xu, Li, Yan, Ma, Shahidehpour, "Hierarchical Central-Local Inverter-Based Voltage Control ...", IEEE TSG 14(3) (2023) 1868-1879, 10.1109/tsg.2022.3213776 | Abstract | Central stage plus affine local rule in PV power | Command assumed to arrive |
| Karagiannopoulos, Aristidou, Hug, "Data-Driven Local Control Design ...", IEEE TSG 10(6) (2019) 6461-6471, 10.1109/tsg.2019.2905348 | Abstract | Local rules that imitate an optimal power flow without communication | No command at all |
| Yuan, Feng, Shi, Cortes, IEEE TSG 2025, 10.1109/tsg.2025.3610124, arXiv 2507.18158 | Record | Stability over communication graphs | Treatment of failing links to be read in full |

## What this means for the claims

1. Local control for generators that have lost their link is **not new**, nor is optimising it offline per generator (first two rows;
   the authors of the first claim to be the first to develop such strategies). The paper must not claim either.
2. Not found in these searches: a local rule whose reliance on the last central command depends on the age of that command,
   compared with fitted time-out rules over a range of link availability. The previews of the first two papers (2027-01-01) do not
   contradict this. Remaining conditions: their method sections are unread, and IEEE Xplore and Scopus are not searched.
3. The new baseline `switch_setpoint` is the strongest form of the published ingredients (set-point plus local correction,
   time-out, fitted local rule). If it ties with the proposed rule, the contribution is the comparison and the stability
   check, not the rule.

## Field practice

- Power factor 1 as fallback is documented for one field deployment: Ortmann, Rubin, Scozzafava, Lehmann, Bolognani, Dorfler,
  ISGT Europe 2023, 10.1109/isgteurope56780.2023.10408057 (arXiv 2305.06702, full text searched): after five minutes
  without measurements the controller instructs the inverters to operate at power factor 1, and inverters that no longer
  receive commands do the same. One deployment is not "field practice" in general.
- That IEEE 2030.5 / CSIP units return to a default control (IEEE 1547-2018 Category B volt-var) after a time-out is stated by
  Tadese et al.; the profile itself has not been read.

## Records verified (title, authors, DOI) in Crossref or arXiv

Jabr 2018 (10.1109/tpwrs.2017.2734694); Lin, Bitar 2018 (10.1109/tpwrs.2017.2700472); Baker, Bernstein, Dall'Anese, Zhao 2018
(10.1109/tpwrs.2017.2735379); Bolognani, Carli, Cavraro, Zampieri 2019 (10.1109/tcns.2019.2921268); Zhou, Farivar, Liu, Chen, Low
(10.1109/tac.2020.2994184); Yuan, Cavraro, Singh, Cortes (10.1109/tpwrs.2023.3268684, arXiv 2209.12956); Cui, Li, Zhang, EPSR 211
(2022) 108609 (10.1016/j.epsr.2022.108609, arXiv 2110.01126); Gupta, Mehrizi-Sani, Chatzivasileiadis, Kekatos, IEEE L-CSS 7 (2023)
1957-1962 (10.1109/lcsys.2023.3283388, arXiv 2301.01440); Stanojev, Guo, Hug (10.1109/tpwrs.2025.3528752, arXiv 2204.02837);
Comden, Wang, Bernstein, PESGM 2023 (10.1109/pesgm52003.2023.10252194); Wang, Xie, Yang, Zhang, Wang, Cheng, IEEE TSG 14(5) (2023)
3681-3695 (10.1109/tsg.2023.3236724); Lu, Fu, Gao, Shi, Liu, IJEPES 147 (2023) 108886 (10.1016/j.ijepes.2022.108886); Majumder,
Vosughi, Mustafa, Warner, Srivastava, IEEE Access 11 (2023) 64397-64429 (10.1109/access.2023.3278281).

## Update 2027-01-01

- From the reference lists of the two papers, still to be read: Schacht et al., CIRED 2017 (equal output limits after a link
  failure); Liu et al., IET Renew. Power Gener. 2020, 10.1049/iet-rpg.2019.0742 (different decentralised strategies under severe
  cyber failures); Ji et al., Applied Energy 2018, 10.1016/j.apenergy.2018.07.065 (local voltage control curves tuned centrally; no
  communication failure in the title).
- Contradiction between sources: Liu et al. 2022 (107569) state that IEEE 1547-2018 requires a generator that loses communication to
  stop operating at once; Tadese et al. state a return to a default control after a time-out. The standard must be checked before
  either statement is repeated.
- Age of information in grid control (OpenAlex, abstracts read): Jiang, Li, Guo, Yu, Luo, "Freshness-Aware Game-Theoretic DER Coordination for Voltage
  Regulation under Communication-Delayed Measurements", WSES 2026, 127-132, 10.1109/wses70604.2026.11683086: each agent adjusts its
  coordination confidence to the age of the measurements, with a fallback beyond a threshold. Close in idea; it concerns measurements at the
  coordinating side, not the last command at an inverter. Full text to be read. Fisser, Timm-Giel, SmartGridComm 2021,
  10.1109/smartgridcomm51999.2021.9632290: a communication protocol for low age of information in low-voltage grids; no control rule.
- Yang et al. (arXiv 2612.10661), introduction read: fallback modes of resources after a loss of communication are full output, holding the last
  command, or a default limit, with CSIP 2.1 among the sources.
