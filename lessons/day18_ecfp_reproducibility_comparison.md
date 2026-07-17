# DeepChem Day 18: ECFP 重复实验与流程比较

Date: 2026-07-14

## 本课目标

Day17 发现 GraphConv 的单次 test MAE 会随 seed 波动。为了避免拿“GraphConv 的五次均值”与“ECFP 的一次结果”作不对等比较，本课为 ECFP + Random Forest 也运行同样的五个 seed。

之后比较三个完整流程：

```text
ECFP + Random Forest
RDKitDescriptors + Random Forest
GraphConv + GraphConvModel
```

## 受控条件

三者共用：

- Delaney/ESOL；
- scaffold split；
- `NormalizationTransformer`；
- 原始 log-solubility 尺度上的 MAE；
- seed `7, 21, 42, 99, 123`。

ECFP 和 RDKitDescriptors 都使用 100 棵树的 Random Forest；GraphConv 使用 Day17 已固定的两层 `[64, 64]` 图卷积和 20 epochs。模型家族不同是有意保留的现实工作流差异。

## 运行

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day18_ecfp_reproducibility_comparison.py
```

输出：

```text
DeepChem/reports/day18_ecfp_reproducibility_comparison.json
DeepChem/reports/day18_ecfp_reproducibility_comparison_report.md
```

## 如何解释

先看每个流程的 test MAE 均值、样本标准差和范围，再看平均 test-train gap。

```text
小均值：在这个固定任务上的较低典型预测误差。
小标准差：对模型随机性的较低敏感性。
小 test-train gap：较小的训练到新 scaffold 的泛化落差。
```

不能只挑最小的一次 test MAE，也不能把这张表解释成“某种分子表示永远更好”。尤其 GraphConv 与另外两个流程同时改变了表示和模型家族。

## 自测问题

1. 为什么 Day18 必须为 ECFP 补做多 seed 实验？
2. 为什么“最低 test MAE”不能替代“test MAE 均值 ± 标准差”？
3. 这张表能支持什么层级的结论，不能支持什么层级的结论？
4. 如果你的目标是只研究表示差异，如何修改实验设计？
