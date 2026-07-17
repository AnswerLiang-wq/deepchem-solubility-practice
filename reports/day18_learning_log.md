# DeepChem Day 18 Learning Log

Date: 2026-07-14

## Topic

ECFP 基线的重复性检查，以及三条分子性质预测流程的受控比较。

## Goal

为 ECFP + Random Forest 补做五个随机种子，随后只以均值、样本标准差和范围比较 ECFP、RDKitDescriptors 与 GraphConv 流程。

## Rule

不能用任一流程的最低单次 MAE 来宣布胜负。GraphConv 与 Random Forest 流程的比较是“完整工作流”比较，因为表示和模型家族同时变化。

## Result

| Pipeline | Test MAE mean ± sample std | Mean test-train gap |
| --- | ---: | ---: |
| ECFP + Random Forest | 1.3133 ± 0.0147 | 0.9882 |
| RDKitDescriptors + Random Forest | 0.6885 ± 0.0115 | 0.5273 |
| GraphConv | 1.3157 ± 0.0606 | 0.3974 |

在这个固定 Delaney/ESOL scaffold-split 练习中，RDKitDescriptors + Random Forest 的重复运行平均 test MAE 最低。ECFP + Random Forest 与 GraphConv 的平均 test MAE 相近，二者差异远小于 GraphConv 的波动范围，因此不能宣称其中一者稳定更好。

ECFP 的 test-train gap 更大，说明它在训练集上拟合得更紧但对新 scaffold 的落差更明显。GraphConv 的 gap 较小，不能单独解释为泛化更好，因为其训练 MAE 本身也更高；必须同时看 train MAE 和 test MAE。

详细运行记录：

```text
DeepChem/reports/day18_ecfp_reproducibility_comparison.json
DeepChem/reports/day18_ecfp_reproducibility_comparison_report.md
```

## What I should remember

重复实验将“单次成绩”转化为“典型表现与波动范围”。在小数据、scaffold split 和深度模型场景下，这一步通常比立即调参更重要。
