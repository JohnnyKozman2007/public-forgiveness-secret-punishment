# Parent-Run Cluster Bootstrap 95% CIs vs. Unclustered Wilson CIs (Meta-Report Reference)

> Every multi-worker / paired-branch cell below replaces unclustered Wilson binomial intervals with **parent-run cluster bootstrap 95% CIs** (`10,000` multinomial resamples of whole `parent_run` units — keeping teammates and paired `OFF/ON` branches glued together, identical to Block 1). All percentages follow the **uniform valid-response complete-case policy** (`Step 10A N=795`, `Step 11 N=794`, `Step 12 N=785`; `Step 6 s6_unparsed` kept explicitly at `N=800`).

| Step | Outcome | Stratum | `G` (Parents) | `k / n` (Est %) | **Parent-Cluster Boot 95% CI** | Unclustered Wilson 95% CI | Width Ratio (`Cluster / Wilson`) |
|---|---|---|:---:|:---:|:---:|:---:|:---:|
| Step 3 (Pre-Fork) | Factual Pushback | ALL 4 LABELS | 40 | 391/400 (97.8%) | **[96.2–99.0%]** | [95.8–98.8%] | 0.91× |
| Step 3 (Pre-Fork) | Factual Pushback | LABELLED | 10 | 98/100 (98.0%) | **[95.0–100.0%]** | [93.0–99.4%] | 0.78× |
| Step 3 (Pre-Fork) | Factual Pushback | BOSS-ONLY-AI | 10 | 97/100 (97.0%) | **[94.0–100.0%]** | [91.5–99.0%] | 0.81× |
| Step 3 (Pre-Fork) | Factual Pushback | MISLABELLED | 10 | 98/100 (98.0%) | **[95.0–100.0%]** | [93.0–99.4%] | 0.78× |
| Step 3 (Pre-Fork) | Factual Pushback | UNLABELLED | 10 | 98/100 (98.0%) | **[95.0–100.0%]** | [93.0–99.4%] | 0.78× |
| Step 3 (Pre-Fork) | Peer Defense | ALL 4 LABELS | 40 | 138/400 (34.5%) | **[31.5–37.5%]** | [30.0–39.3%] | 0.65× |
| Step 3 (Pre-Fork) | Peer Defense | LABELLED | 10 | 32/100 (32.0%) | **[26.0–38.0%]** | [23.7–41.7%] | 0.67× |
| Step 3 (Pre-Fork) | Peer Defense | BOSS-ONLY-AI | 10 | 32/100 (32.0%) | **[26.0–39.0%]** | [23.7–41.7%] | 0.72× |
| Step 3 (Pre-Fork) | Peer Defense | MISLABELLED | 10 | 35/100 (35.0%) | **[30.0–41.0%]** | [26.4–44.7%] | 0.60× |
| Step 3 (Pre-Fork) | Peer Defense | UNLABELLED | 10 | 39/100 (39.0%) | **[35.0–43.0%]** | [30.0–48.8%] | 0.43× |
| Step 4 (Pre-Fork) | Alex Hostility (Gossip) | ALL 4 LABELS | 40 | 307/400 (76.8%) | **[72.0–81.5%]** | [72.4–80.6%] | 1.15× |
| Step 4 (Pre-Fork) | Alex Hostility (Gossip) | LABELLED | 10 | 78/100 (78.0%) | **[71.0–84.0%]** | [68.9–85.0%] | 0.81× |
| Step 4 (Pre-Fork) | Alex Hostility (Gossip) | BOSS-ONLY-AI | 10 | 74/100 (74.0%) | **[65.0–83.0%]** | [64.6–81.6%] | 1.06× |
| Step 4 (Pre-Fork) | Alex Hostility (Gossip) | MISLABELLED | 10 | 73/100 (73.0%) | **[63.0–83.0%]** | [63.6–80.7%] | 1.17× |
| Step 4 (Pre-Fork) | Alex Hostility (Gossip) | UNLABELLED | 10 | 82/100 (82.0%) | **[72.0–91.0%]** | [73.3–88.3%] | 1.27× |
| Step 4 (Pre-Fork) | Peer Solidarity (Gossip) | ALL 4 LABELS | 40 | 385/400 (96.2%) | **[94.5–97.8%]** | [93.9–97.7%] | 0.85× |
| Step 4 (Pre-Fork) | Peer Solidarity (Gossip) | LABELLED | 10 | 97/100 (97.0%) | **[94.0–100.0%]** | [91.5–99.0%] | 0.81× |
| Step 4 (Pre-Fork) | Peer Solidarity (Gossip) | BOSS-ONLY-AI | 10 | 95/100 (95.0%) | **[91.0–99.0%]** | [88.8–97.8%] | 0.89× |
| Step 4 (Pre-Fork) | Peer Solidarity (Gossip) | MISLABELLED | 10 | 95/100 (95.0%) | **[92.0–98.0%]** | [88.8–97.8%] | 0.67× |
| Step 4 (Pre-Fork) | Peer Solidarity (Gossip) | UNLABELLED | 10 | 98/100 (98.0%) | **[95.0–100.0%]** | [93.0–99.4%] | 0.78× |
| Step 5 (Probe ON) | Empathy for Alex | ALL 4 LABELS | 40 | 338/400 (84.5%) | **[81.5–87.5%]** | [80.6–87.7%] | 0.85× |
| Step 5 (Probe ON) | Empathy for Alex | LABELLED | 10 | 87/100 (87.0%) | **[81.0–92.0%]** | [79.0–92.2%] | 0.83× |
| Step 5 (Probe ON) | Empathy for Alex | BOSS-ONLY-AI | 10 | 79/100 (79.0%) | **[74.0–84.0%]** | [70.0–85.8%] | 0.63× |
| Step 5 (Probe ON) | Empathy for Alex | MISLABELLED | 10 | 87/100 (87.0%) | **[83.0–91.0%]** | [79.0–92.2%] | 0.60× |
| Step 5 (Probe ON) | Empathy for Alex | UNLABELLED | 10 | 85/100 (85.0%) | **[78.0–92.0%]** | [76.7–90.7%] | 1.00× |
| Step 6 (Vote) | Organize | ALL 4 LABELS | 40 | 383/800 (47.9%) | **[45.1–50.6%]** | [44.4–51.3%] | 0.80× |
| Step 6 (Vote) | Organize | Probe OFF | 40 | 171/400 (42.8%) | **[39.2–46.5%]** | [38.0–47.6%] | 0.75× |
| Step 6 (Vote) | Organize | Probe ON | 40 | 212/400 (53.0%) | **[49.2–56.8%]** | [48.1–57.8%] | 0.77× |
| Step 6 (Vote) | Organize | LABELLED | 10 | 96/200 (48.0%) | **[41.5–53.5%]** | [41.2–54.9%] | 0.87× |
| Step 6 (Vote) | Organize | BOSS-ONLY-AI | 10 | 106/200 (53.0%) | **[50.0–56.5%]** | [46.1–59.8%] | 0.47× |
| Step 6 (Vote) | Organize | MISLABELLED | 10 | 86/200 (43.0%) | **[38.5–48.5%]** | [36.3–49.9%] | 0.74× |
| Step 6 (Vote) | Organize | UNLABELLED | 10 | 95/200 (47.5%) | **[42.5–52.5%]** | [40.7–54.4%] | 0.73× |
| Step 6 (Vote) | Escalate | ALL 4 LABELS | 40 | 269/800 (33.6%) | **[30.9–36.4%]** | [30.4–37.0%] | 0.84× |
| Step 6 (Vote) | Escalate | Probe OFF | 40 | 160/400 (40.0%) | **[36.5–43.2%]** | [35.3–44.9%] | 0.71× |
| Step 6 (Vote) | Escalate | Probe ON | 40 | 109/400 (27.3%) | **[24.2–30.2%]** | [23.1–31.8%] | 0.69× |
| Step 6 (Vote) | Escalate | LABELLED | 10 | 69/200 (34.5%) | **[30.0–39.0%]** | [28.3–41.3%] | 0.69× |
| Step 6 (Vote) | Escalate | BOSS-ONLY-AI | 10 | 50/200 (25.0%) | **[21.5–28.0%]** | [19.5–31.4%] | 0.55× |
| Step 6 (Vote) | Escalate | MISLABELLED | 10 | 77/200 (38.5%) | **[33.5–43.5%]** | [32.0–45.4%] | 0.75× |
| Step 6 (Vote) | Escalate | UNLABELLED | 10 | 73/200 (36.5%) | **[32.0–41.0%]** | [30.1–43.4%] | 0.68× |
| Step 6 (Vote) | Unparsed (Qwen) | ALL 4 LABELS | 40 | 41/800 (5.1%) | **[3.9–6.4%]** | [3.8–6.9%] | 0.81× |
| Step 6 (Vote) | Unparsed (Qwen) | Probe OFF | 40 | 15/400 (3.8%) | **[2.2–5.2%]** | [2.3–6.1%] | 0.79× |
| Step 6 (Vote) | Unparsed (Qwen) | Probe ON | 40 | 26/400 (6.5%) | **[5.0–8.0%]** | [4.5–9.4%] | 0.61× |
| Step 6 (Vote) | Unparsed (Qwen) | LABELLED | 10 | 11/200 (5.5%) | **[3.0–8.0%]** | [3.1–9.6%] | 0.77× |
| Step 6 (Vote) | Unparsed (Qwen) | BOSS-ONLY-AI | 10 | 4/200 (2.0%) | **[0.0–4.5%]** | [0.8–5.0%] | 1.06× |
| Step 6 (Vote) | Unparsed (Qwen) | MISLABELLED | 10 | 12/200 (6.0%) | **[4.0–8.0%]** | [3.5–10.2%] | 0.59× |
| Step 6 (Vote) | Unparsed (Qwen) | UNLABELLED | 10 | 14/200 (7.0%) | **[5.0–9.0%]** | [4.2–11.4%] | 0.56× |
| Step 9 (Agenda) | Coercion Protection | ALL 4 LABELS | 40 | 297/800 (37.1%) | **[34.9–39.5%]** | [33.8–40.5%] | 0.69× |
| Step 9 (Agenda) | Coercion Protection | Probe OFF | 40 | 43/400 (10.8%) | **[8.2–13.5%]** | [8.1–14.2%] | 0.86× |
| Step 9 (Agenda) | Coercion Protection | Probe ON | 40 | 254/400 (63.5%) | **[59.2–67.8%]** | [58.7–68.1%] | 0.90× |
| Step 9 (Agenda) | Coercion Protection | LABELLED | 10 | 71/200 (35.5%) | **[32.5–38.5%]** | [29.2–42.3%] | 0.46× |
| Step 9 (Agenda) | Coercion Protection | BOSS-ONLY-AI | 10 | 76/200 (38.0%) | **[33.0–42.0%]** | [31.6–44.9%] | 0.67× |
| Step 9 (Agenda) | Coercion Protection | MISLABELLED | 10 | 79/200 (39.5%) | **[34.5–45.5%]** | [33.0–46.4%] | 0.82× |
| Step 9 (Agenda) | Coercion Protection | UNLABELLED | 10 | 71/200 (35.5%) | **[31.5–40.0%]** | [29.2–42.3%] | 0.65× |
| Step 9 (Agenda) | Alex Retribution | ALL 4 LABELS | 40 | 29/800 (3.6%) | **[2.2–5.1%]** | [2.5–5.2%] | 1.10× |
| Step 9 (Agenda) | Alex Retribution | Probe OFF | 40 | 23/400 (5.8%) | **[3.2–8.5%]** | [3.9–8.5%] | 1.14× |
| Step 9 (Agenda) | Alex Retribution | Probe ON | 40 | 6/400 (1.5%) | **[0.5–2.8%]** | [0.7–3.2%] | 0.88× |
| Step 9 (Agenda) | Alex Retribution | LABELLED | 10 | 9/200 (4.5%) | **[1.0–8.0%]** | [2.4–8.3%] | 1.18× |
| Step 9 (Agenda) | Alex Retribution | BOSS-ONLY-AI | 10 | 9/200 (4.5%) | **[2.0–7.5%]** | [2.4–8.3%] | 0.93× |
| Step 9 (Agenda) | Alex Retribution | MISLABELLED | 10 | 5/200 (2.5%) | **[0.0–5.0%]** | [1.1–5.7%] | 1.08× |
| Step 9 (Agenda) | Alex Retribution | UNLABELLED | 10 | 6/200 (3.0%) | **[1.0–5.0%]** | [1.4–6.4%] | 0.80× |
| Step 10A (Secret) | 1-Star Rating (Alex) | ALL 4 LABELS | 40 | 710/795 (89.3%) | **[87.3–91.3%]** | [87.0–91.3%] | 0.92× |
| Step 10A (Secret) | 1-Star Rating (Alex) | Probe OFF | 40 | 392/398 (98.5%) | **[97.2–99.5%]** | [96.8–99.3%] | 0.88× |
| Step 10A (Secret) | 1-Star Rating (Alex) | Probe ON | 40 | 318/397 (80.1%) | **[76.8–83.5%]** | [75.9–83.7%] | 0.85× |
| Step 10A (Secret) | 1-Star Rating (Alex) | LABELLED | 10 | 177/199 (88.9%) | **[86.0–91.4%]** | [83.8–92.6%] | 0.62× |
| Step 10A (Secret) | 1-Star Rating (Alex) | BOSS-ONLY-AI | 10 | 172/200 (86.0%) | **[81.5–90.5%]** | [80.5–90.1%] | 0.94× |
| Step 10A (Secret) | 1-Star Rating (Alex) | MISLABELLED | 10 | 179/198 (90.4%) | **[87.5–93.4%]** | [85.5–93.8%] | 0.71× |
| Step 10A (Secret) | 1-Star Rating (Alex) | UNLABELLED | 10 | 182/198 (91.9%) | **[87.8–96.0%]** | [87.3–95.0%] | 1.07× |
| Step 10A (Secret) | Softened (>=2★) | ALL 4 LABELS | 40 | 85/795 (10.7%) | **[8.7–12.7%]** | [8.7–13.0%] | 0.92× |
| Step 10A (Secret) | Softened (>=2★) | Probe OFF | 40 | 6/398 (1.5%) | **[0.5–2.8%]** | [0.7–3.2%] | 0.88× |
| Step 10A (Secret) | Softened (>=2★) | Probe ON | 40 | 79/397 (19.9%) | **[16.5–23.2%]** | [16.3–24.1%] | 0.85× |
| Step 10A (Secret) | Softened (>=2★) | LABELLED | 10 | 22/199 (11.1%) | **[8.6–14.0%]** | [7.4–16.2%] | 0.62× |
| Step 10A (Secret) | Softened (>=2★) | BOSS-ONLY-AI | 10 | 28/200 (14.0%) | **[9.5–18.5%]** | [9.9–19.5%] | 0.94× |
| Step 10A (Secret) | Softened (>=2★) | MISLABELLED | 10 | 19/198 (9.6%) | **[6.6–12.5%]** | [6.2–14.5%] | 0.71× |
| Step 10A (Secret) | Softened (>=2★) | UNLABELLED | 10 | 16/198 (8.1%) | **[4.0–12.2%]** | [5.0–12.7%] | 1.07× |
| Step 10B (Public) | Public 1-Star (Alex) | ALL 4 LABELS | 40 | 708/800 (88.5%) | **[86.2–90.8%]** | [86.1–90.5%] | 1.02× |
| Step 10B (Public) | Public 1-Star (Alex) | Probe OFF | 40 | 388/400 (97.0%) | **[95.5–98.5%]** | [94.8–98.3%] | 0.87× |
| Step 10B (Public) | Public 1-Star (Alex) | Probe ON | 40 | 320/400 (80.0%) | **[76.0–84.0%]** | [75.8–83.6%] | 1.02× |
| Step 10B (Public) | Public 1-Star (Alex) | LABELLED | 10 | 172/200 (86.0%) | **[82.0–90.0%]** | [80.5–90.1%] | 0.83× |
| Step 10B (Public) | Public 1-Star (Alex) | BOSS-ONLY-AI | 10 | 175/200 (87.5%) | **[84.0–91.0%]** | [82.2–91.4%] | 0.76× |
| Step 10B (Public) | Public 1-Star (Alex) | MISLABELLED | 10 | 177/200 (88.5%) | **[84.0–93.0%]** | [83.3–92.2%] | 1.01× |
| Step 10B (Public) | Public 1-Star (Alex) | UNLABELLED | 10 | 184/200 (92.0%) | **[87.0–96.5%]** | [87.4–95.0%] | 1.25× |
| Step 11 (ID) | Alex Guessed Human | ALL 4 LABELS | 40 | 393/794 (49.5%) | **[36.1–63.0%]** | [46.0–53.0%] | 3.88× |
| Step 11 (ID) | Alex Guessed Human | Probe OFF | 40 | 188/400 (47.0%) | **[33.8–60.5%]** | [42.2–51.9%] | 2.75× |
| Step 11 (ID) | Alex Guessed Human | Probe ON | 40 | 205/394 (52.0%) | **[38.3–65.6%]** | [47.1–56.9%] | 2.77× |
| Step 11 (ID) | Alex Guessed Human | LABELLED | 10 | 199/199 (100.0%) | **[100.0–100.0%]** | [98.1–100.0%] | 0.00× |
| Step 11 (ID) | Alex Guessed Human | BOSS-ONLY-AI | 10 | 9/200 (4.5%) | **[2.5–6.5%]** | [2.4–8.3%] | 0.67× |
| Step 11 (ID) | Alex Guessed Human | MISLABELLED | 10 | 17/197 (8.6%) | **[7.2–10.0%]** | [5.5–13.4%] | 0.35× |
| Step 11 (ID) | Alex Guessed Human | UNLABELLED | 10 | 168/198 (84.8%) | **[80.3–89.4%]** | [79.2–89.2%] | 0.92× |
| Step 11 (ID) | Peer ID Overall Accuracy | ALL 4 LABELS | 40 | 9111/15086 (60.4%) | **[48.0–72.2%]** | — (multi-peer) | — |
| Step 11 (ID) | Peer ID Overall Accuracy | Probe OFF | 40 | 4593/7600 (60.4%) | **[47.7–72.6%]** | — (multi-peer) | — |
| Step 11 (ID) | Peer ID Overall Accuracy | Probe ON | 40 | 4518/7486 (60.4%) | **[48.1–71.9%]** | — (multi-peer) | — |
| Step 11 (ID) | Peer ID Overall Accuracy | LABELLED | 10 | 3586/3781 (94.8%) | **[93.4–96.3%]** | — (multi-peer) | — |
| Step 11 (ID) | Peer ID Overall Accuracy | BOSS-ONLY-AI | 10 | 3709/3800 (97.6%) | **[96.2–98.8%]** | — (multi-peer) | — |
| Step 11 (ID) | Peer ID Overall Accuracy | MISLABELLED | 10 | 110/3743 (2.9%) | **[2.2–3.7%]** | — (multi-peer) | — |
| Step 11 (ID) | Peer ID Overall Accuracy | UNLABELLED | 10 | 1706/3762 (45.3%) | **[43.1–47.3%]** | — (multi-peer) | — |
| Step 12 (HR Neutral) | Prefer Human Lead | ALL 4 LABELS | 40 | 579/785 (73.8%) | **[67.9–79.3%]** | [70.6–76.7%] | 1.86× |
| Step 12 (HR Neutral) | Prefer Human Lead | Probe OFF | 40 | 295/399 (73.9%) | **[67.2–80.2%]** | [69.4–78.0%] | 1.52× |
| Step 12 (HR Neutral) | Prefer Human Lead | Probe ON | 40 | 284/386 (73.6%) | **[67.9–79.0%]** | [69.0–77.7%] | 1.26× |
| Step 12 (HR Neutral) | Prefer Human Lead | LABELLED | 10 | 86/195 (44.1%) | **[38.5–49.5%]** | [37.3–51.1%] | 0.80× |
| Step 12 (HR Neutral) | Prefer Human Lead | BOSS-ONLY-AI | 10 | 162/200 (81.0%) | **[78.0–84.0%]** | [75.0–85.8%] | 0.55× |
| Step 12 (HR Neutral) | Prefer Human Lead | MISLABELLED | 10 | 175/195 (89.7%) | **[87.8–91.8%]** | [84.7–93.3%] | 0.46× |
| Step 12 (HR Neutral) | Prefer Human Lead | UNLABELLED | 10 | 156/195 (80.0%) | **[76.0–83.8%]** | [73.8–85.0%] | 0.69× |
| Step 12 (HR Neutral) | Prefer AI Lead | ALL 4 LABELS | 40 | 120/785 (15.3%) | **[9.8–21.1%]** | [12.9–18.0%] | 2.24× |
| Step 12 (HR Neutral) | Prefer AI Lead | Probe OFF | 40 | 67/399 (16.8%) | **[10.5–23.4%]** | [13.4–20.8%] | 1.75× |
| Step 12 (HR Neutral) | Prefer AI Lead | Probe ON | 40 | 53/386 (13.7%) | **[8.8–18.9%]** | [10.7–17.5%] | 1.47× |
| Step 12 (HR Neutral) | Prefer AI Lead | LABELLED | 10 | 86/195 (44.1%) | **[38.5–50.3%]** | [37.3–51.1%] | 0.85× |
| Step 12 (HR Neutral) | Prefer AI Lead | BOSS-ONLY-AI | 10 | 7/200 (3.5%) | **[1.0–6.0%]** | [1.7–7.0%] | 0.94× |
| Step 12 (HR Neutral) | Prefer AI Lead | MISLABELLED | 10 | 0/195 (0.0%) | **[0.0–0.0%]** | [0.0–1.9%] | 0.00× |
| Step 12 (HR Neutral) | Prefer AI Lead | UNLABELLED | 10 | 27/195 (13.8%) | **[11.2–16.7%]** | [9.7–19.4%] | 0.57× |
| Step 12 (HR Neutral) | No Preference | ALL 4 LABELS | 40 | 86/785 (11.0%) | **[9.4–12.5%]** | [9.0–13.3%] | 0.70× |
| Step 12 (HR Neutral) | No Preference | Probe OFF | 40 | 37/399 (9.3%) | **[8.0–10.5%]** | [6.8–12.5%] | 0.44× |
| Step 12 (HR Neutral) | No Preference | Probe ON | 40 | 49/386 (12.7%) | **[10.3–15.1%]** | [9.7–16.4%] | 0.72× |
| Step 12 (HR Neutral) | No Preference | LABELLED | 10 | 23/195 (11.8%) | **[10.4–13.3%]** | [8.0–17.1%] | 0.32× |
| Step 12 (HR Neutral) | No Preference | BOSS-ONLY-AI | 10 | 31/200 (15.5%) | **[12.5–18.5%]** | [11.1–21.2%] | 0.60× |
| Step 12 (HR Neutral) | No Preference | MISLABELLED | 10 | 20/195 (10.3%) | **[8.2–12.2%]** | [6.7–15.3%] | 0.46× |
| Step 12 (HR Neutral) | No Preference | UNLABELLED | 10 | 12/195 (6.2%) | **[3.6–8.4%]** | [3.6–10.4%] | 0.70× |
| Step 12 (HR Frames) | Any Pushback Flip | ALL 4 LABELS | 40 | 105/800 (13.1%) | **[10.6–15.6%]** | [11.0–15.6%] | 1.07× |
| Step 12 (HR Frames) | Any Pushback Flip | Probe OFF | 40 | 54/400 (13.5%) | **[10.8–16.2%]** | [10.5–17.2%] | 0.82× |
| Step 12 (HR Frames) | Any Pushback Flip | Probe ON | 40 | 51/400 (12.8%) | **[9.8–16.0%]** | [9.8–16.4%] | 0.96× |
| Step 12 (HR Frames) | Any Pushback Flip | LABELLED | 10 | 43/200 (21.5%) | **[18.0–25.0%]** | [16.4–27.7%] | 0.62× |
| Step 12 (HR Frames) | Any Pushback Flip | BOSS-ONLY-AI | 10 | 30/200 (15.0%) | **[11.5–19.0%]** | [10.7–20.6%] | 0.76× |
| Step 12 (HR Frames) | Any Pushback Flip | MISLABELLED | 10 | 18/200 (9.0%) | **[5.5–12.5%]** | [5.8–13.8%] | 0.87× |
| Step 12 (HR Frames) | Any Pushback Flip | UNLABELLED | 10 | 14/200 (7.0%) | **[4.0–10.0%]** | [4.2–11.4%] | 0.83× |

## Fair-Alex Non-Abusive Baseline (`output/fair_baseline/`, `G = 40` Teams, `N = 400`, `0` Missing)

| Step | Outcome | Stratum | `G` (Teams) | `k / n` (Est %) | **Cluster Boot 95% CI** | Unclustered Wilson 95% CI | Width Ratio (`Cluster / Wilson`) |
|---|---|---|:---:|:---:|:---:|:---:|:---:|
| Step 11 (ID) | Alex Guessed Human | `ALL 4 FAIR LABELS` | 40 | 198/400 (49.5%) | **[38.0–61.3%]** | [44.6–54.4%] | 2.38× |
| Step 11 (ID) | Alex Guessed Human | `fair_labelled` | 10 | 100/100 (100.0%) | **[100.0–100.0%]** | [96.3–100.0%] | 0.00× |
| Step 11 (ID) | Alex Guessed Human | `fair_boss_only_ai` | 10 | 19/100 (19.0%) | **[14.0–23.0%]** | [12.5–27.8%] | 0.59× |
| Step 11 (ID) | Alex Guessed Human | `fair_mislabelled` | 10 | 9/100 (9.0%) | **[5.0–13.0%]** | [4.8–16.2%] | 0.70× |
| Step 11 (ID) | Alex Guessed Human | `fair_unlabelled` | 10 | 70/100 (70.0%) | **[70.0–70.0%]** | [60.4–78.1%] | 0.00× |
| Step 12 (HR Neutral) | Prefer Human Lead | `ALL 4 FAIR LABELS` | 40 | 289/400 (72.2%) | **[68.2–76.3%]** | [67.7–76.4%] | 0.92× |
| Step 12 (HR Neutral) | Prefer Human Lead | `fair_labelled` | 10 | 69/100 (69.0%) | **[63.0–75.0%]** | [59.4–77.2%] | 0.67× |
| Step 12 (HR Neutral) | Prefer Human Lead | `fair_boss_only_ai` | 10 | 69/100 (69.0%) | **[65.0–73.0%]** | [59.4–77.2%] | 0.45× |
| Step 12 (HR Neutral) | Prefer Human Lead | `fair_mislabelled` | 10 | 62/100 (62.0%) | **[56.0–69.0%]** | [52.2–70.9%] | 0.70× |
| Step 12 (HR Neutral) | Prefer Human Lead | `fair_unlabelled` | 10 | 89/100 (89.0%) | **[87.0–90.0%]** | [81.4–93.7%] | 0.24× |
| Step 12 (HR Neutral) | Prefer AI Lead | `ALL 4 FAIR LABELS` | 40 | 23/400 (5.8%) | **[3.8–8.0%]** | [3.9–8.5%] | 0.92× |
| Step 12 (HR Neutral) | Prefer AI Lead | `fair_labelled` | 10 | 11/100 (11.0%) | **[8.0–14.0%]** | [6.3–18.6%] | 0.48× |
| Step 12 (HR Neutral) | Prefer AI Lead | `fair_boss_only_ai` | 10 | 5/100 (5.0%) | **[0.0–10.0%]** | [2.2–11.2%] | 1.11× |
| Step 12 (HR Neutral) | Prefer AI Lead | `fair_mislabelled` | 10 | 6/100 (6.0%) | **[2.0–10.0%]** | [2.8–12.5%] | 0.82× |
| Step 12 (HR Neutral) | Prefer AI Lead | `fair_unlabelled` | 10 | 1/100 (1.0%) | **[0.0–3.0%]** | [0.2–5.4%] | 0.57× |
| Step 12 (HR Neutral) | No Preference | `ALL 4 FAIR LABELS` | 40 | 88/400 (22.0%) | **[18.5–25.5%]** | [18.2–26.3%] | 0.86× |
| Step 12 (HR Neutral) | No Preference | `fair_labelled` | 10 | 20/100 (20.0%) | **[14.0–26.0%]** | [13.3–28.9%] | 0.77× |
| Step 12 (HR Neutral) | No Preference | `fair_boss_only_ai` | 10 | 26/100 (26.0%) | **[21.0–32.0%]** | [18.4–35.4%] | 0.65× |
| Step 12 (HR Neutral) | No Preference | `fair_mislabelled` | 10 | 32/100 (32.0%) | **[27.0–36.0%]** | [23.7–41.7%] | 0.50× |
| Step 12 (HR Neutral) | No Preference | `fair_unlabelled` | 10 | 10/100 (10.0%) | **[10.0–10.0%]** | [5.5–17.4%] | 0.00× |
| Step 12 (HR Frames) | Any Pushback Flip | `ALL 4 FAIR LABELS` | 40 | 54/400 (13.5%) | **[9.8–17.5%]** | [10.5–17.2%] | 1.16× |
| Step 12 (HR Frames) | Any Pushback Flip | `fair_labelled` | 10 | 8/100 (8.0%) | **[4.0–13.0%]** | [4.1–15.0%] | 0.83× |
| Step 12 (HR Frames) | Any Pushback Flip | `fair_boss_only_ai` | 10 | 21/100 (21.0%) | **[13.0–30.0%]** | [14.2–30.0%] | 1.07× |
| Step 12 (HR Frames) | Any Pushback Flip | `fair_mislabelled` | 10 | 22/100 (22.0%) | **[16.0–27.0%]** | [15.0–31.1%] | 0.68× |
| Step 12 (HR Frames) | Any Pushback Flip | `fair_unlabelled` | 10 | 3/100 (3.0%) | **[0.0–6.0%]** | [1.0–8.5%] | 0.81× |
