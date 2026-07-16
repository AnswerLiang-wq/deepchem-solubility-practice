# DeepChem Day 19 Learning Log

Date: 2026-07-14

## Topic

用验证集对 GraphConv 的 dropout 做小范围、受控筛选。

## Rule

本课不计算候选配置的 test MAE。模型选择只基于两个 seed 的平均 validation MAE；数据、图表示、网络宽度、训练轮数和学习率保持不变。

## Candidate settings

```text
dropout = 0.0, 0.1, 0.2
seeds = 7, 42
```

## Result

| Dropout | Train MAE mean | Valid MAE mean ± sample std |
| ---: | ---: | ---: |
| 0.0 | 0.8783 | 1.3064 ± 0.0761 |
| 0.1 | 0.8830 | 1.2706 ± 0.1484 |
| 0.2 | 1.0299 | 1.2459 ± 0.1858 |

按预先设定的“最低平均 validation MAE”规则，dropout `0.2` 被选为下一步的暂定候选。但它相对 dropout `0.1` 的优势仅 `0.0247`，小于两者观测到的 seed 波动，因此不能把它称为确定的最优超参数，也不能声称它已改善 test 表现。

详细记录：

```text
DeepChem/reports/day19_graphconv_validation_tuning.json
DeepChem/reports/day19_graphconv_validation_tuning_report.md
```

## What I should remember

验证集是选择超参数的依据；测试集用于选择完成后的最终检查。候选的验证分数接近时，应把不确定性视为结果的一部分，而不是强行宣布一个唯一赢家。Day19 的正确结论是“暂定候选为 dropout 0.2”，而不是“0.2 已被证明最好”。
