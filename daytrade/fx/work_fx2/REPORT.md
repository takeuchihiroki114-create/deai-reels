# FX2: ICT / SMC / session / price action, RR 1:1, 9 pairs, 1m exits

**No survivor. No finalist.py.** No config has t>3 in both halves and none reaches 70%. Only one cluster passes 60% in both halves with enough sample (20:00 NY reversion to the day open, see near misses); it fails neighbour checks and is rejected.

All t values are the trade-weighted day-clustered ratio t (lead's formula), never fxlib t_day. SLIP=0.2 unless stated. News entries within 5 min of releases were NOT excluded or surcharged (nothing survived to need it), so results near releases are optimistic.

Null = sign-flip per day (all pairs and concepts flipped together; same entry time, pair and distance), same statistic. 200 draws (stage 2: 40).

|stage|configs|best design t|null best-of-N median / 95%|best min(t design, t validate)|null median / 95%|max design win|null median / 95%|
|-|-|-|-|-|-|-|-|
|1 pooled|37884|3.15|2.48 / 3.31|2.02|1.22 / 1.77|57.3|57.4 / 60.4|
|2 per pair|158568|4.32|3.51 / 4.14|2.36|1.95 / 2.31|62.0|59.5 / 61.4|
|3 confluence (seeds picked on design, so null is too lenient)|3339|4.51|2.58 / 3.40|2.55|1.25 / 1.98|65.2|58.8 / 61.9|

Plus follow-up looks: about 120 (evening reversion, extreme-day continuation) and 370 Monday configs. See stress.py, monday.py.

## One line per concept (stage 1, pooled; config chosen on DESIGN by t; best of all tf x window x distance x follow/fade)

Names: brk=close beyond level, swp=wick beyond and close inside, fbk=closed beyond then back inside (judas), ~=resting limit, cam/piv=pivots, mid/wo/dop mag=toward midnight/weekly/17:00 open, pd=premium-discount.

|concept|configs|chosen|design n / win / avgR / t|validate n / win / avgR / t|
|-|-|-|-|-|
|ADR0.6|252|ADR0.6 15m ASIA A100 fade|3682 / 50.5 / +0.018 / +1.05|3339 / 51.1 / +0.009 / +0.54|
|ADR0.8|252|ADR0.8 60m ASIA A100 fade|1369 / 53.3 / +0.041 / +1.35|1195 / 51.6 / +0.018 / +0.58|
|ADR1.0|252|ADR1.0 60m NYKZ A100 fade|1858 / 50.6 / +0.023 / +1.61|1580 / 47.5 / -0.021 / -1.29|
|ADR1.3|238|ADR1.3 60m NYKZ A100 fade|806 / 53.2 / +0.042 / +1.82|614 / 55.7 / +0.074 / +2.91|
|ADRx0.6|252|ADRx0.6 5m ASIA A100 fade|3049 / 51.2 / +0.018 / +0.94|2836 / 49.8 / -0.011 / -0.58|
|ADRx0.8|252|ADRx0.8 15m NYKZ A100 fade|4620 / 51.1 / +0.012 / +1.23|4282 / 48.5 / -0.002 / -0.16|
|ADRx1.0|252|ADRx1.0 15m NYKZ A100 fade|2453 / 51.7 / +0.021 / +1.53|2232 / 49.0 / +0.004 / +0.26|
|ADRx1.3|196|ADRx1.3 5m NYKZ A50 fade|1144 / 56.6 / +0.084 / +2.65|996 / 51.9 / +0.056 / +1.64|
|BBmr20_2.0|252|BBmr20_2.0 60m LKZ A100 follow|5048 / 51.1 / +0.009 / +0.83|4289 / 47.8 / -0.019 / -1.63|
|BBmr20_3.0|252|BBmr20_3.0 60m NYKZ P40 fade|1021 / 55.0 / +0.106 / +3.15|878 / 53.6 / +0.048 / +1.37|
|BBmr48_2.0|252|BBmr48_2.0 60m NYKZ STR fade|3188 / 50.8 / +0.014 / +0.85|2883 / 49.0 / -0.003 / -0.21|
|BBmr48_3.0|252|BBmr48_3.0 60m LKZ A25 fade|515 / 54.2 / +0.076 / +1.51|446 / 51.3 / +0.021 / +0.38|
|BOS2|252|BOS2 60m NYKZ A100 follow|3892 / 49.9 / +0.001 / +0.11|3566 / 48.5 / -0.003 / -0.29|
|BOS5|252|BOS5 60m LKZ STR fade|3395 / 50.2 / -0.000 / -0.02|3077 / 49.2 / -0.006 / -0.41|
|CHoCH2|252|CHoCH2 60m LKZ A50 fade|4397 / 50.5 / +0.006 / +0.35|3933 / 47.2 / -0.054 / -3.23|
|CHoCH5|252|CHoCH5 60m NYKZ STR follow|1783 / 51.1 / +0.031 / +1.66|1645 / 47.3 / -0.050 / -2.53|
|FVGCElim~|252|FVGCElim~ 60m NYKZ A50 follow|3297 / 52.1 / +0.029 / +1.84|2909 / 47.6 / -0.032 / -2.14|
|FVGbigCElim~|252|FVGbigCElim~ 60m ASIA A50 fade|1661 / 53.6 / +0.066 / +2.38|1480 / 48.9 / -0.013 / -0.48|
|FVGbiglim~|252|FVGbiglim~ 60m ASIA A100 fade|2058 / 53.2 / +0.031 / +1.64|1848 / 47.9 / -0.016 / -0.84|
|FVGbigmom|252|FVGbigmom 60m ASIA A100 fade|2508 / 52.4 / +0.028 / +1.43|2283 / 48.2 / -0.022 / -1.18|
|FVGbigret|252|FVGbigret 60m ASIA A100 fade|2346 / 51.5 / +0.013 / +0.72|2149 / 50.0 / -0.011 / -0.63|
|FVGlim~|252|FVGlim~ 60m NYKZ A100 follow|3870 / 51.2 / +0.016 / +1.80|3404 / 47.6 / -0.022 / -2.63|
|FVGmom|252|FVGmom 60m NYKZ A100 follow|5325 / 49.7 / +0.011 / +1.23|4744 / 48.0 / -0.019 / -2.14|
|FVGret|252|FVGret 60m LKZ A100 follow|4582 / 50.5 / +0.015 / +1.38|4333 / 49.1 / -0.019 / -1.84|
|MSSdisp2|252|MSSdisp2 60m NYKZ A25 follow|1002 / 52.2 / +0.023 / +0.65|950 / 46.8 / -0.072 / -1.93|
|MSSdisp5|252|MSSdisp5 60m NYKZ A25 follow|722 / 55.1 / +0.093 / +2.24|672 / 46.4 / -0.089 / -1.99|
|MSSsweep2|252|MSSsweep2 60m LKZ A50 fade|2095 / 51.5 / +0.030 / +1.21|1854 / 47.1 / -0.055 / -2.27|
|MSSsweep5|252|MSSsweep5 60m NYKZ A100 follow|724 / 50.1 / +0.020 / +1.10|685 / 46.3 / -0.042 / -2.03|
|MSSsweepdisp2|252|MSSsweepdisp2 60m NYKZ A50 fade|397 / 53.7 / +0.048 / +1.11|392 / 44.9 / -0.058 / -1.29|
|MSSsweepdisp5|252|MSSsweepdisp5 15m NYKZ P40 follow|1138 / 51.3 / +0.038 / +1.20|1071 / 45.5 / -0.085 / -2.80|
|NR7|252|NR7 60m LKZ A100 fade|4461 / 50.0 / +0.006 / +0.61|4301 / 48.4 / -0.020 / -2.02|
|OBlim~|252|OBlim~ 60m LKZ A50 fade|3317 / 49.7 / +0.007 / +0.41|2999 / 48.4 / -0.018 / -1.14|
|OBret|252|OBret 60m ASIA A50 fade|4034 / 51.5 / +0.026 / +1.69|3587 / 48.8 / -0.024 / -1.54|
|OTE0.5_2~|252|OTE0.5_2~ 60m SB A100 fade|2895 / 48.2 / +0.004 / +0.38|2520 / 48.0 / +0.000 / +0.00|
|OTE0.5_5~|252|OTE0.5_5~ 60m SB A50 fade|1632 / 49.1 / +0.016 / +0.86|1418 / 47.5 / +0.001 / +0.07|
|OTE0.705_2~|252|OTE0.705_2~ 60m NYKZ P40 follow|1828 / 50.7 / +0.002 / +0.09|1778 / 46.1 / -0.064 / -3.40|
|OTE0.705_5~|252|OTE0.705_5~ 60m LC P20 follow|608 / 55.4 / +0.072 / +1.94|555 / 50.3 / -0.042 / -1.15|
|PO3_mid|238|PO3_mid 5m ASIA A50 follow|4864 / 50.9 / +0.014 / +0.81|4445 / 49.9 / -0.012 / -0.69|
|PO3_wo|252|PO3_wo 60m LKZ P40 follow|1386 / 52.5 / +0.037 / +1.39|1222 / 48.6 / -0.036 / -1.31|
|SMT20|252|SMT20 60m LKZ A50 follow|3479 / 50.4 / +0.014 / +0.85|3514 / 47.9 / -0.025 / -1.64|
|SMT60|252|SMT60 5m NYKZ A100 fade|10757 / 49.5 / +0.004 / +0.91|10309 / 48.3 / -0.009 / -1.87|
|SMT_PD|252|SMT_PD 60m NYKZ A25 fade|1525 / 51.3 / +0.020 / +0.80|1355 / 49.7 / -0.006 / -0.22|
|SMTlag20|252|SMTlag20 60m ASIA A100 fade|3599 / 49.5 / +0.001 / +0.06|3762 / 48.8 / -0.015 / -1.34|
|SMTlag60|252|SMTlag60 60m LKZ P40 fade|2261 / 52.2 / +0.030 / +1.35|2242 / 48.9 / -0.036 / -1.79|
|SMTrej20|252|SMTrej20 15m NYKZ A100 fade|6727 / 49.5 / +0.005 / +1.02|6701 / 49.3 / -0.001 / -0.22|
|SMTrej60|252|SMTrej60 5m NYKZ A100 fade|8424 / 49.9 / +0.010 / +1.91|8560 / 48.9 / -0.004 / -0.76|
|breaker|252|breaker 60m NYKZ A100 follow|2574 / 50.2 / +0.007 / +0.71|2286 / 49.2 / -0.015 / -1.33|
|breakerlim~|252|breakerlim~ 60m NYKZ A50 follow|1980 / 49.3 / +0.003 / +0.19|1787 / 47.2 / -0.043 / -2.22|
|brk_AMD_asiaICT|238|brk_AMD_asiaICT 15m ASIA P40 follow|2754 / 51.8 / +0.033 / +1.43|2541 / 49.1 / -0.021 / -0.90|
|brk_AMD_asiaLon|210|brk_AMD_asiaLon 60m NYKZ A50 follow|3016 / 49.4 / +0.012 / +0.76|2796 / 48.2 / -0.036 / -2.24|
|brk_EQ2|252|brk_EQ2 60m LKZ A100 fade|2324 / 50.3 / +0.005 / +0.40|2086 / 48.4 / -0.009 / -0.73|
|brk_EQ5|252|brk_EQ5 60m SB P40 follow|598 / 51.3 / +0.049 / +1.38|592 / 45.1 / -0.055 / -1.74|
|brk_Mon|252|brk_Mon 5m ASIA A100 follow|4667 / 50.3 / +0.001 / +0.11|4397 / 50.0 / -0.003 / -0.24|
|brk_PD|252|brk_PD 60m ASIA A100 fade|5907 / 50.6 / +0.005 / +0.38|5887 / 47.5 / -0.029 / -2.52|
|brk_PW|252|brk_PW 15m LKZ A25 follow|2610 / 51.4 / +0.020 / +0.95|2280 / 47.6 / -0.054 / -2.37|
|brk_asiaICT|238|brk_asiaICT 5m ASIA P40 follow|5602 / 50.4 / +0.008 / +0.44|5224 / 49.6 / -0.021 / -1.21|
|brk_asiaLon|210|brk_asiaLon 60m NYKZ A100 follow|6380 / 49.6 / +0.001 / +0.11|5908 / 48.5 / -0.018 / -2.44|
|brk_cam3|252|brk_cam3 60m NYKZ A100 follow|5044 / 49.1 / +0.006 / +0.68|4540 / 49.4 / -0.008 / -0.90|
|brk_cam4|252|brk_cam4 15m ASIA A50 follow|3002 / 52.2 / +0.049 / +2.02|2699 / 51.1 / +0.008 / +0.34|
|brk_dInside|252|brk_dInside 5m all A25 follow|2859 / 52.4 / +0.052 / +2.58|2653 / 51.2 / +0.019 / +0.92|
|brk_dNR7|252|brk_dNR7 5m ASIA A25 follow|1533 / 53.8 / +0.068 / +2.27|1451 / 49.6 / -0.016 / -0.52|
|brk_don20|252|brk_don20 60m ASIA A50 fade|6305 / 50.3 / +0.005 / +0.29|6100 / 49.3 / -0.012 / -0.71|
|brk_don60|252|brk_don60 60m ASIA P40 fade|3578 / 51.0 / +0.008 / +0.35|3607 / 49.0 / -0.010 / -0.51|
|brk_lonICT|196|brk_lonICT 60m SB A100 follow|4142 / 49.9 / +0.010 / +1.58|3854 / 44.8 / -0.022 / -3.19|
|brk_lonOR|196|brk_lonOR 60m SB P40 follow|4070 / 49.4 / +0.022 / +1.55|3794 / 45.1 / -0.046 / -3.84|
|brk_london|168|brk_london 60m SB A100 follow|4796 / 48.6 / +0.006 / +0.86|4526 / 45.1 / -0.026 / -3.86|
|brk_nyOR|126|brk_nyOR 60m SB P40 fade|2452 / 51.4 / +0.004 / +0.26|2025 / 46.7 / -0.020 / -1.72|
|brk_nyam|126|brk_nyam 60m all P40 fade|7105 / 52.8 / +0.016 / +1.41|6780 / 50.5 / -0.010 / -1.39|
|brk_piv1|252|brk_piv1 60m ASIA A25 follow|3174 / 51.4 / +0.020 / +0.80|2957 / 48.7 / -0.038 / -1.60|
|brk_piv2|252|brk_piv2 60m LKZ STR follow|894 / 52.3 / +0.054 / +1.44|773 / 49.5 / -0.014 / -0.33|
|brk_pivP|252|brk_pivP 60m ASIA A100 follow|10071 / 49.5 / -0.000 / -0.02|9496 / 49.0 / -0.013 / -2.39|
|brk_tokyo|210|brk_tokyo 60m NYKZ A100 follow|6455 / 49.2 / -0.003 / -0.36|5956 / 48.4 / -0.018 / -2.45|
|brk_wyck|210|brk_wyck 15m LKZ A100 fade|2083 / 50.5 / +0.009 / +0.71|1626 / 46.2 / -0.025 / -1.86|
|dbl_neck2|252|dbl_neck2 60m LKZ A50 fade|2528 / 52.1 / +0.032 / +1.68|2348 / 48.3 / -0.037 / -1.98|
|dbl_neck5|252|dbl_neck5 60m SB A100 fade|653 / 48.5 / +0.007 / +0.43|588 / 48.5 / +0.006 / +0.37|
|disp1.5|252|disp1.5 60m NYKZ A100 follow|4007 / 49.7 / +0.003 / +0.25|3655 / 49.0 / -0.014 / -1.25|
|disp2.5|252|disp2.5 15m NYKZ P20 follow|1999 / 53.4 / +0.062 / +2.09|2014 / 47.4 / -0.057 / -1.97|
|disp4|210|disp4 15m SB P10 follow|633 / 57.3 / +0.127 / +2.32|674 / 53.1 / +0.042 / +0.81|
|dopmag0.15|322|dopmag0.15@1200 15m all A50 follow|4948 / 51.9 / +0.039 / +2.01|4627 / 50.4 / +0.006 / +0.34|
|dopmag0.4|322|dopmag0.4@1200 15m all P20 follow|541 / 56.9 / +0.129 / +2.13|479 / 56.6 / +0.119 / +1.95|
|dopmag0.8|252|dopmag0.8@300 15m all P40 fade|1119 / 53.3 / +0.067 / +1.71|1097 / 48.0 / -0.021 / -0.62|
|engulf|252|engulf 60m ASIA A100 follow|5567 / 49.7 / +0.003 / +0.34|6064 / 50.0 / +0.004 / +0.43|
|engulfX20|252|engulfX20 60m ASIA A50 fade|271 / 52.4 / +0.062 / +1.03|358 / 45.0 / -0.096 / -1.75|
|fbk_AMD_asiaICT|238|fbk_AMD_asiaICT 60m LKZ A100 fade|3690 / 50.4 / +0.009 / +0.86|3589 / 47.8 / -0.022 / -2.08|
|fbk_AMD_asiaLon|210|fbk_AMD_asiaLon 5m NYKZ A100 fade|4594 / 49.5 / +0.003 / +0.55|4353 / 49.5 / -0.006 / -0.93|
|fbk_EQ2|252|fbk_EQ2 60m SB STR fade|605 / 52.7 / +0.044 / +1.22|568 / 45.4 / -0.078 / -2.14|
|fbk_EQ5|252|fbk_EQ5 15m NYKZ P40 fade|1817 / 50.9 / +0.023 / +1.06|1786 / 46.9 / -0.053 / -2.92|
|fbk_Mon|252|fbk_Mon 60m ASIA A100 follow|2229 / 49.7 / +0.006 / +0.39|2100 / 49.3 / -0.009 / -0.58|
|fbk_PD|252|fbk_PD 60m ASIA A50 follow|2916 / 52.9 / +0.044 / +1.98|2698 / 47.9 / -0.042 / -1.93|
|fbk_PW|252|fbk_PW 60m LKZ A100 follow|1178 / 49.8 / +0.015 / +0.86|1083 / 50.0 / -0.012 / -0.65|
|fbk_asiaICT|238|fbk_asiaICT 5m ASIA P40 fade|2660 / 51.3 / +0.027 / +1.22|2762 / 51.0 / +0.000 / +0.01|
|fbk_asiaLon|210|fbk_asiaLon 60m LKZ A100 fade|1708 / 48.8 / -0.006 / -0.34|1714 / 48.4 / -0.037 / -2.25|
|fbk_cam3|252|fbk_cam3 60m ASIA A50 follow|3534 / 52.3 / +0.037 / +1.93|3217 / 48.2 / -0.025 / -1.32|
|fbk_cam4|252|fbk_cam4 15m ASIA P40 fade|1902 / 52.8 / +0.056 / +2.07|1687 / 50.1 / -0.004 / -0.15|
|fbk_dInside|252|fbk_dInside 5m ASIA A50 fade|891 / 52.6 / +0.042 / +1.21|967 / 49.3 / -0.009 / -0.28|
|fbk_dNR7|252|fbk_dNR7 5m SB P40 follow|1117 / 51.1 / +0.034 / +1.33|1164 / 47.0 / -0.021 / -0.93|
|fbk_lonICT|182|fbk_lonICT 5m LKZ A25 follow|352 / 51.4 / +0.029 / +0.45|313 / 46.6 / -0.081 / -1.27|
|fbk_lonOR|196|fbk_lonOR 5m NYKZ A100 fade|13618 / 50.0 / -0.001 / -0.26|13205 / 48.3 / -0.013 / -3.57|
|fbk_london|154|fbk_london 60m all A100 fade|7283 / 49.2 / -0.002 / -0.38|6924 / 46.8 / -0.020 / -4.96|
|fbk_nyOR|126|fbk_nyOR 60m all P40 fade|8407 / 49.1 / -0.012 / -1.41|7200 / 47.0 / -0.037 / -5.64|
|fbk_nyam|126|fbk_nyam 60m SB P40 fade|812 / 49.3 / -0.009 / -0.34|880 / 46.1 / -0.020 / -1.09|
|fbk_piv1|252|fbk_piv1 60m ASIA A50 follow|1216 / 51.5 / +0.044 / +1.34|1077 / 49.1 / -0.016 / -0.50|
|fbk_piv2|238|fbk_piv2 15m ASIA P40 fade|477 / 54.9 / +0.100 / +1.99|393 / 51.9 / +0.037 / +0.75|
|fbk_pivP|252|fbk_pivP 60m ASIA A100 follow|9948 / 49.6 / +0.000 / +0.08|9468 / 49.0 / -0.013 / -2.45|
|fbk_tokyo|210|fbk_tokyo 60m LKZ A100 fade|2436 / 49.5 / +0.002 / +0.13|2383 / 48.2 / -0.026 / -1.87|
|iFVG|252|iFVG 60m NYKZ A100 follow|4531 / 49.2 / +0.004 / +0.46|4111 / 48.1 / -0.015 / -1.84|
|iFVGbig|252|iFVGbig 60m LKZ A100 follow|1274 / 52.4 / +0.021 / +1.20|1167 / 49.8 / +0.011 / +0.57|
|iFVGbiglim~|252|iFVGbiglim~ 60m LKZ A100 follow|1060 / 52.5 / +0.025 / +1.38|974 / 50.1 / -0.003 / -0.18|
|iFVGlim~|252|iFVGlim~ 60m NYKZ A100 follow|3601 / 49.8 / +0.006 / +0.71|3318 / 47.4 / -0.017 / -2.09|
|inside|252|inside 60m ASIA A100 fade|5375 / 49.9 / +0.003 / +0.33|5114 / 49.2 / -0.008 / -0.80|
|judasX_asiaICT|210|judasX_asiaICT 5m LC A50 fade|943 / 56.7 / +0.037 / +1.73|922 / 46.5 / -0.053 / -2.50|
|judasX_asiaLon|210|judasX_asiaLon 15m LKZ A25 follow|980 / 54.1 / +0.073 / +2.08|984 / 51.2 / +0.014 / +0.38|
|limfade_asiaICT~|28|limfade_asiaICT~ 5m all P40 fade|28630 / 48.9 / -0.016 / -2.38|26641 / 48.9 / -0.017 / -2.74|
|limfade_asiaLon~|42|limfade_asiaLon~ 5m SB A100 fade|1735 / 52.3 / +0.034 / +2.34|1473 / 49.6 / +0.001 / +0.05|
|limfade_lonICT~|28|limfade_lonICT~ 5m LKZ A100 fade|1752 / 51.5 / +0.030 / +2.18|1460 / 49.1 / -0.001 / -0.06|
|limfade_lonOR~|42|limfade_lonOR~ 5m SB P40 fade|27503 / 49.2 / -0.009 / -1.39|25063 / 48.2 / -0.030 / -5.54|
|limfade_london~|28|limfade_london~ 5m all A100 fade|21142 / 46.8 / -0.012 / -3.30|19208 / 46.7 / -0.017 / -4.50|
|limfade_nyOR~|42|limfade_nyOR~ 5m all A100 follow|23889 / 48.7 / -0.014 / -6.05|20970 / 47.7 / -0.018 / -7.56|
|limfade_nyam~|28|limfade_nyam~ 5m all A50 follow|11667 / 51.7 / -0.009 / -1.40|10614 / 48.4 / -0.025 / -4.05|
|limfade_tokyo~|28|limfade_tokyo~ 5m LKZ P40 fade|15732 / 48.6 / -0.018 / -1.98|14216 / 48.7 / -0.021 / -2.50|
|midmag0.15|266|midmag0.15@120 15m LKZ A100 follow|3661 / 52.2 / +0.023 / +1.52|3118 / 49.4 / +0.003 / +0.20|
|midmag0.4|252|midmag0.4@180 15m all A100 follow|877 / 52.9 / +0.039 / +1.17|775 / 44.9 / -0.072 / -2.50|
|midmag0.8|182|midmag0.8@600 15m all STR fade|1581 / 52.1 / +0.040 / +2.67|1490 / 49.0 / +0.007 / +0.43|
|outside|252|outside 60m LKZ A100 fade|5289 / 50.0 / +0.003 / +0.29|5672 / 48.8 / -0.017 / -2.02|
|outsideX20|252|outsideX20 60m ASIA A50 fade|476 / 52.5 / +0.068 / +1.45|657 / 46.4 / -0.055 / -1.32|
|pd5d|322|pd5d@120 15m LKZ A100 fade|8506 / 50.0 / +0.008 / +0.83|7949 / 49.5 / -0.000 / -0.02|
|pdDay|322|pdDay@1200 15m all A50 follow|7936 / 51.3 / +0.023 / +1.48|7670 / 49.5 / -0.007 / -0.49|
|pdPD|322|pdPD@300 15m LKZ A25 fade|747 / 52.1 / +0.040 / +0.71|654 / 48.2 / -0.047 / -0.77|
|pdWk|322|pdWk@120 15m LKZ A100 fade|10910 / 50.3 / +0.008 / +0.92|9956 / 49.5 / -0.008 / -0.92|
|pin|252|pin 60m NYKZ A100 fade|3427 / 50.0 / +0.010 / +1.16|2770 / 47.4 / -0.020 / -1.99|
|pinX20|252|pinX20 15m SB A100 follow|4595 / 50.3 / +0.002 / +0.20|3979 / 49.2 / -0.005 / -0.61|
|rndbrk100|252|rndbrk100 60m LKZ A100 fade|8042 / 50.5 / +0.005 / +0.74|5414 / 48.5 / -0.018 / -2.34|
|rndbrk50|252|rndbrk50 60m LKZ A100 fade|14393 / 49.8 / -0.002 / -0.38|10031 / 48.2 / -0.019 / -3.10|
|rndlim100~|70|rndlim100~ 15m ASIA A100 fade|8328 / 50.4 / +0.011 / +1.36|5690 / 49.4 / -0.004 / -0.40|
|rndlim50~|70|rndlim50~ 15m all A100 fade|15030 / 50.2 / +0.010 / +1.64|10682 / 49.1 / -0.012 / -1.52|
|rndrej100|252|rndrej100 60m LKZ P40 fade|6801 / 50.1 / -0.003 / -0.26|4302 / 48.8 / -0.026 / -1.94|
|rndrej50|252|rndrej50 60m LKZ A100 fade|12869 / 49.9 / -0.002 / -0.55|8486 / 49.2 / -0.011 / -1.93|
|swp_AMD_asiaICT|238|swp_AMD_asiaICT 15m ASIA A100 fade|2199 / 50.5 / +0.007 / +0.52|2020 / 50.3 / -0.010 / -0.71|
|swp_AMD_asiaLon|210|swp_AMD_asiaLon 15m NYKZ A100 fade|3443 / 49.7 / +0.004 / +0.67|3108 / 49.1 / -0.012 / -1.77|
|swp_EQ2|252|swp_EQ2 60m ASIA A25 fade|1768 / 52.1 / +0.032 / +1.28|1823 / 48.1 / -0.048 / -2.04|
|swp_EQ5|252|swp_EQ5 15m NYKZ A50 fade|2453 / 50.9 / +0.021 / +1.43|2207 / 48.4 / -0.026 / -1.78|
|swp_Mon|252|swp_Mon 15m NYKZ A50 fade|2621 / 50.1 / +0.012 / +0.78|2348 / 47.9 / -0.033 / -2.02|
|swp_PD|252|swp_PD 15m NYKZ A100 fade|4052 / 49.7 / +0.003 / +0.44|3806 / 48.6 / -0.018 / -2.33|
|swp_PW|252|swp_PW 60m NYKZ A100 fade|1309 / 48.4 / +0.007 / +0.60|1011 / 47.4 / -0.031 / -2.12|
|swp_asiaICT|238|swp_asiaICT 15m ASIA A50 fade|3241 / 51.0 / +0.015 / +0.77|3001 / 50.5 / -0.007 / -0.36|
|swp_asiaLon|210|swp_asiaLon 15m NYKZ A100 fade|7384 / 49.6 / -0.002 / -0.28|6751 / 49.7 / -0.008 / -1.58|
|swp_cam3|252|swp_cam3 15m SB A50 follow|7132 / 50.0 / +0.003 / +0.36|6430 / 47.2 / -0.027 / -2.87|
|swp_cam4|252|swp_cam4 60m LKZ A50 follow|2515 / 50.7 / +0.009 / +0.41|2271 / 47.2 / -0.050 / -2.34|
|swp_dInside|252|swp_dInside 5m all A25 fade|2352 / 52.7 / +0.048 / +2.20|2303 / 49.5 / -0.014 / -0.64|
|swp_dNR7|252|swp_dNR7 15m ASIA P40 fade|1015 / 53.0 / +0.060 / +1.85|1009 / 49.6 / -0.014 / -0.47|
|swp_don20|252|swp_don20 15m NYKZ A100 fade|15553 / 49.3 / +0.003 / +0.68|14942 / 48.5 / -0.008 / -1.64|
|swp_don60|252|swp_don60 15m NYKZ A100 fade|10355 / 49.5 / +0.006 / +0.90|9959 / 48.9 / -0.004 / -0.59|
|swp_lonICT|196|swp_lonICT 15m LKZ A100 fade|380 / 51.3 / +0.029 / +0.97|328 / 54.3 / +0.026 / +0.81|
|swp_lonOR|196|swp_lonOR 5m NYKZ A100 fade|12002 / 49.5 / -0.002 / -0.61|11420 / 47.8 / -0.019 / -5.70|
|swp_london|168|swp_london 15m NYKZ A100 fade|8428 / 49.3 / +0.002 / +0.34|7840 / 47.3 / -0.018 / -3.23|
|swp_nyOR|126|swp_nyOR 60m SB A50 follow|2615 / 46.5 / -0.017 / -2.50|2099 / 44.0 / -0.029 / -4.09|
|swp_nyam|126|swp_nyam 15m SB A100 follow|2883 / 49.8 / -0.004 / -0.90|2562 / 45.4 / -0.010 / -2.16|
|swp_piv1|252|swp_piv1 15m SB A100 follow|4856 / 49.8 / +0.004 / +0.60|4397 / 47.9 / -0.010 / -1.50|
|swp_piv2|252|swp_piv2 15m ASIA A50 fade|720 / 54.4 / +0.092 / +2.41|602 / 50.0 / -0.021 / -0.47|
|swp_pivP|252|swp_pivP 60m LKZ A50 follow|5117 / 49.8 / -0.005 / -0.44|4718 / 48.1 / -0.043 / -3.57|
|swp_tokyo|210|swp_tokyo 5m LKZ A100 fade|12863 / 49.3 / -0.003 / -0.53|12361 / 49.3 / -0.012 / -2.02|
|swp_wyck|210|swp_wyck 60m ASIA A100 fade|243 / 54.7 / +0.073 / +1.83|220 / 55.5 / +0.028 / +0.70|
|womag0.15|308|womag0.15@120 15m LKZ A100 follow|3187 / 49.8 / -0.003 / -0.29|2859 / 46.7 / -0.025 / -2.25|
|womag0.4|322|womag0.4@300 15m LKZ P40 fade|277 / 53.4 / +0.078 / +1.25|249 / 51.0 / -0.019 / -0.30|
|womag0.8|322|womag0.8@180 15m all A50 fade|6286 / 52.3 / +0.036 / +2.06|6139 / 48.3 / -0.032 / -1.91|

## Near misses, all rejected
- Reversion to the 17:00 NY open at 20:00 NY, move 0.4-0.8 ATR, move with the 5-day trend, 20 pips: 62.4% / 60.6%, avgR +0.24 / +0.19, t 3.05 / 2.59, 16/17 years, SLIP=1.0 t 2.54 / 2.06; n=279/259 over 165/178 days. Neighbours fail: 19:30 and 20:30 NY have design t near 0 or negative, 21:00 onward loses, the 0.25-0.4 ATR bin is flat in validate.
- That effect is mostly Sunday evening (72% / 70% on only 44 / 66 days). Monday-only grid: measured from Friday's close at 20:00 it LOSES in validate. Validate signals are mostly shorts (bid rises after the open), the pattern a wide Sunday spread leaves in bid-only bars. Broader version (>=0.25 ATR, 20:00): 56.2% / 56.1%, t 1.90 / 1.96, and negative at SLIP=3 in both halves. This split was found after looking at both halves.
- NY-morning continuation once the day range exceeds 1.3-1.75 ATR: about 51-55% design, 50-54% validate, avgR about +0.04 to +0.07, t 1.2-1.7 each half at best; negative for 0.25 ATR distances.
- Hourly close beyond 3 sigma in 07-10 NY, followed: 55.0% / 53.6%, t 3.15 / 1.37.
- Confluence raises design (brk_dInside + any other: t 4.51, 55.3%) but not validate (t 1.66, 52.4%).

## Limits of the test
- Bid bars with an hourly median spread; no real Sunday-open or news spreads.
- Per window and concept only the first long and first short signal per day are taken.
- Resting limits: fill needs trade-through, no TP in fill minute, SL counted in fill minute; their "fade" is an opposite market order at the bar after the fill.
- Volume-based Wyckoff features were not tested (no volume used).
