# DeepChem Day 22 Learning Log

Date: 2026-07-14

## Topic

检验 Day21 中 GraphConv 与 RDKit descriptor Random Forest 的分子级错误模式，是否能跨五个匹配随机 seed 保持稳定。

## Rule

数据划分、测试分子、原始标签尺度和两条模型管线均固定；每个 seed 都训练一对模型。除比较同 seed 的模型间 top-10 重叠外，还比较每个模型自身的 top-10 集合在不同 seed 间的重叠。

“某模型在至少 4/5 个 seed 中误差更低”只是便于描述的稳定性阈值，不是统计显著性检验。

## Result

| Measure | Result |
| --- | ---: |
| GraphConv test MAE | `1.2885 ± 0.0633` |
| Descriptor RF test MAE | `0.6888 ± 0.0082` |
| GraphConv-favoured molecules in at least 4/5 seeds | `19 / 113` |
| Descriptor-RF-favoured molecules in at least 4/5 seeds | `65 / 113` |
| Mixed/no stable winner | `29 / 113` |
| GraphConv internal top-10 overlap | `6.0 / 10` on average |
| Descriptor RF internal top-10 overlap | `9.3 / 10` on average |
| Matched GraphConv–Descriptor RF top-10 overlap | `1.8 / 10` on average |

Descriptor RF 在全部五个 seed 中都具有更低的整体 MAE，也在更多分子上稳定地具有更低误差。与此同时，两模型间的 top-10 难例重叠始终很低（`1–2` 个），而 GraphConv 自己的 top-10 有中等稳定性（`5–7` 个重叠）、Descriptor RF 自己的 top-10 有很高稳定性（`9–10` 个重叠）。因此，在这个固定数据集与协议下，“两模型有不完全相同的稳定难例”不再只是 seed 7 的偶然观察。

这并不改变整体结论：Descriptor RF 仍是当前任务上明显更强的单模型；也不允许我们将错误差异解释成化学机制，或在已查看的测试集上选择/宣传一个集成模型。

详细记录：

```text
DeepChem/reports/day22_error_pattern_stability.json
DeepChem/reports/day22_error_pattern_stability_report.md
```

## What I should remember

低的“模型间难例重叠”本身不是模型互补性的证据。必须先确认每个模型自己的难例身份不会随 seed 任意漂移；即便稳定，也还需要独立验证集或新的外部测试集来评估任何集成策略。
