# DeepChem Day 20 Learning Log

Date: 2026-07-14

## Topic

验证集选择后的 GraphConv dropout `0.2` 参考评估，以及与 dropout `0.0` 的配对比较。

## Rule

固定 Day17 的数据、模型架构、训练轮数和五个 seed，只改变 dropout。以 `selected test MAE − baseline test MAE` 的逐 seed 配对差值判断方向与一致性。

## Result

| Configuration | Test MAE mean ± sample std | Mean test-train gap |
| --- | ---: | ---: |
| Baseline dropout 0.0 | 1.3157 ± 0.0606 | 0.3974 |
| Selected dropout 0.2 | 1.2885 ± 0.0633 | 0.3061 |

五个 matched seed 的平均配对差值为：

```text
selected test MAE − baseline test MAE = -0.0272 ± 0.0785
improved seeds = 3 / 5
```

dropout `0.2` 的平均值略低，但配对差值的波动大于平均改善，且并非所有 seed 都改善。因此正确结论是“存在微弱但不稳定的改善信号”，不是“dropout 0.2 已经证明优于 baseline”。

详细记录：

```text
DeepChem/reports/day20_graphconv_post_selection_evaluation.json
DeepChem/reports/day20_graphconv_post_selection_evaluation_report.md
```

## What I should remember

validation-based selection与 test-based evaluation 是不同步骤。即使采用了正确顺序，若测试集已经在之前的学习中被查看，最终结果也应被诚实地描述为 post-selection reference，而不是严格的未见测试集结论。配对差值能够帮助分离 dropout 改动与 seed 随机性的影响，但小样本和较大波动仍限制结论强度。
