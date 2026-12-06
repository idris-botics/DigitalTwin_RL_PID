# Training reward against evaluation return (POST HOC, PRE-VALIDATION, simulated)

Validation seeds 40000..40039. "Zero action" holds the residual reference gains. Mean over scenarios (all, feasible or not); median and share refer to the paired difference policy minus zero action. Higher is better.

| regime | reward | zero action mean | policy | policy mean | median difference | share of scenarios better |
|---|---|---|---|---|---|---|
| static | evaluation (w_band 0) | -6.818 | ppo_s0 | -6.983 | -0.070 | 30 % |
| static | evaluation (w_band 0) | -6.818 | ppo_s1 | -7.125 | -0.339 | 15 % |
| static | evaluation (w_band 0) | -6.818 | ppo_s2 | -6.963 | -0.156 | 18 % |
| static | evaluation (w_band 0) | -6.818 | ppo_s3 | -7.038 | -0.258 | 22 % |
| static | evaluation (w_band 0) | -6.818 | ppo_s4 | -6.934 | -0.079 | 15 % |
| static | training (w_band 1) | -47.082 | ppo_s0 | -43.225 | +1.929 | 72 % |
| static | training (w_band 1) | -47.082 | ppo_s1 | -40.792 | +0.134 | 52 % |
| static | training (w_band 1) | -47.082 | ppo_s2 | -46.076 | +0.715 | 80 % |
| static | training (w_band 1) | -47.082 | ppo_s3 | -46.254 | +0.526 | 82 % |
| static | training (w_band 1) | -47.082 | ppo_s4 | -45.638 | +1.344 | 72 % |
| changes | evaluation (w_band 0) | -15.573 | ppo_s0 | -14.849 | -0.101 | 38 % |
| changes | evaluation (w_band 0) | -15.573 | ppo_s1 | -14.820 | -0.486 | 20 % |
| changes | evaluation (w_band 0) | -15.573 | ppo_s2 | -14.917 | -0.183 | 28 % |
| changes | evaluation (w_band 0) | -15.573 | ppo_s3 | -15.339 | -0.179 | 25 % |
| changes | evaluation (w_band 0) | -15.573 | ppo_s4 | -14.550 | -0.040 | 45 % |
| changes | training (w_band 1) | -65.295 | ppo_s0 | -58.812 | +4.503 | 75 % |
| changes | training (w_band 1) | -65.295 | ppo_s1 | -56.288 | +2.187 | 70 % |
| changes | training (w_band 1) | -65.295 | ppo_s2 | -60.829 | +2.549 | 80 % |
| changes | training (w_band 1) | -65.295 | ppo_s3 | -61.021 | +1.850 | 85 % |
| changes | training (w_band 1) | -65.295 | ppo_s4 | -59.569 | +3.078 | 82 % |
