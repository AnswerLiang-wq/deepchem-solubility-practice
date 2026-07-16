# DeepChem Day 23 Learning Log

Date: 2026-07-15

## Topic

在不读取 test 预测或 test 指标的前提下，用 validation MAE 筛选 GraphConv 与 Descriptor RF 的预先定义线性融合权重。

## Rule

使用五个匹配 seed。对每个 seed，固定两条模型管线并生成 validation 预测；只比较 `w ∈ {0, 0.25, 0.5, 0.75, 1}`：

```text
w × Descriptor RF + (1 − w) × GraphConv
```

以五次平均 validation MAE 最低的权重作为选择规则。端点也纳入候选，因此“无融合优于最佳单模型”是完全有效的结果。

## Result

| Descriptor RF weight | Prediction rule | Validation MAE (mean ± sample std) |
| ---: | --- | ---: |
| `0.00` | GraphConv only | `1.3148 ± 0.1133` |
| `0.25` | 25% Descriptor RF + 75% GraphConv | `1.0862 ± 0.0849` |
| `0.50` | equal blend | `0.8808 ± 0.0566` |
| `0.75` | 75% Descriptor RF + 25% GraphConv | `0.7295 ± 0.0251` |
| `1.00` | Descriptor RF only | `0.6938 ± 0.0097` |

按预先声明的最低平均 validation MAE 规则，选中 `w=1.00`，即 Descriptor RF 单模型；次优的 `w=0.75` 高出 `0.0356`。`w=0.75` 只在 1/5 个 seed 中优于两个单模型，不能提供稳定的融合优势。

因此，这一组预先定义的线性融合不支持加入 GraphConv。它并不与 Day22 的不同难例相矛盾：不同难例只提供“融合可能有用”的理由；是否有净收益仍由整个验证集上的误差决定。

脚本没有读取 test prediction、test label 或 test MAE；不过 validation 集此前用于 Day19，因此这里仍是探索性、教学性的选择练习，而不是新的最终模型选择结论。

详细记录：

```text
DeepChem/reports/day23_validation_ensemble_screen.json
DeepChem/reports/day23_validation_ensemble_screen_report.md
```

## What I should remember

不同难例是探索融合的理由，不是融合有效的证据。权重属于模型选择过程，必须由 validation 或独立训练折内预测决定；test 集只能在选择完成后使用一次作预先界定的评估。
