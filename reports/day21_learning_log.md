# DeepChem Day 21 Learning Log

Date: 2026-07-14

## Topic

GraphConv 与 RDKit descriptor Random Forest 在同一测试分子上的误差比较。

## Rule

使用同一个 scaffold test 集、同一 seed（7）和原始 log-solubility 标签尺度。比较逐分子绝对误差、top-10 难例重叠与宽泛的芳香环分组；这些都是诊断信号，不是机制结论。

## Result

| Measure | Result |
| --- | ---: |
| GraphConv MAE | 1.2519 |
| Descriptor RF MAE | 0.6774 |
| GraphConv lower-error molecules | 30 / 113 |
| Descriptor RF lower-error molecules | 83 / 113 |
| Absolute-error correlation | 0.2275 |
| Shared molecules in top-10 errors | 2 |

Descriptor RF 在三个宽泛的芳香环分组中都具有更低的平均误差。GraphConv 在 30 个分子上更准确，且两个模型的最大错误仅少量重叠，说明二者不是在完全相同的分子上失败；这只是进一步分析模型互补性的线索，不能抵消整体 MAE 差距，也不能证明任何化学机制。

本次诊断记录的 RDKit 版本为 `2025.03.6`，便于解释与早期环境结果之间的极小数值差异。

详细记录：

```text
DeepChem/reports/day21_graphconv_descriptor_error_analysis.json
DeepChem/reports/day21_graphconv_descriptor_error_analysis_report.md
```

## What I should remember

总体 MAE 与分子级误差回答不同问题。一个模型整体较好，不代表它在每一个分子上都更好；一个分组的误差差异也不证明该化学特征导致了模型失败。正确的结论需要同时保留“Descriptor RF 整体更好”和“两个模型存在不完全重合的难例”这两条信息。
