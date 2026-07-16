# DeepChem Day 17 Learning Log

Date: 2026-07-14

## Topic

GraphConv 基线的重复性与随机性检查。

## Goal

在不改变数据、图表示、模型结构或训练轮数的前提下，使用五个随机种子重复训练，并报告 test MAE 的均值与样本标准差。

## Experimental rule

只有随机种子可以变；每次训练使用独立临时模型目录。这样测到的变化才能主要归因于模型训练过程中的随机性，而非数据划分、架构或旧 checkpoint。

## Result

五次运行的结果：

| Seed | Train MAE | Valid MAE | Test MAE |
| ---: | ---: | ---: | ---: |
| 7 | 0.8981 | 1.3602 | 1.3516 |
| 21 | 0.9354 | 1.4576 | 1.2793 |
| 42 | 0.8585 | 1.2526 | 1.3326 |
| 99 | 0.8875 | 1.3878 | 1.3839 |
| 123 | 1.0119 | 1.1478 | 1.2312 |

聚合结果：

```text
test MAE mean ± sample std = 1.3157 ± 0.0606
test MAE range = 1.2312 to 1.3839
mean test-train MAE gap = 0.3974
```

详细记录：

```text
DeepChem/reports/day17_graphconv_reproducibility.json
DeepChem/reports/day17_graphconv_reproducibility_report.md
```

## What I should remember

单次最低 MAE 不是典型表现。均值描述典型水平，标准差描述在同一实验条件下的波动；二者都需要结合 train/test gap 一起解释。本次 GraphConv 的单次 `1.2901` 落在五次运行范围内，因此不能单凭该数值宣称它优于 ECFP 基线。
