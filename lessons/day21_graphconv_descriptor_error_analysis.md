# DeepChem Day 21: GraphConv 与 Descriptor 模型的分子级误差分析

Date: 2026-07-14

## 本课目标

平均 MAE 告诉我们整体表现，却不告诉我们“哪些分子错得最多”以及“两个模型是否在相同分子上失败”。Day21 在同一 scaffold test 集上比较：

```text
GraphConv（dropout 0.2，seed 7）
RDKitDescriptors + Random Forest（seed 7）
```

两者的真实标签和预测值都恢复到原始 log-solubility 尺度后，再计算逐分子绝对误差。

## 检查问题

- 哪个模型在更多测试分子上绝对误差更低？
- 两个模型的最大错误分子是否重叠？
- 芳香环数为 `0`、`1`、`2+` 的分子组中，误差是否呈现不同模式？
- 哪些现象只是进一步实验的假设，而不能被误读为化学机制？

## 运行

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day21_graphconv_descriptor_error_analysis.py
```

输出：

```text
DeepChem/reports/day21_graphconv_descriptor_error_analysis.json
DeepChem/reports/day21_graphconv_descriptor_error_analysis_report.md
```

## 如何读表

`GraphConv − descriptor absolute error`：

```text
负值：GraphConv 在该分子上误差更低。
正值：Descriptor Random Forest 在该分子上误差更低。
```

“top-10 error overlap”表示两个模型是否在相同分子上最不可靠。低重叠不等于其中一个模型化学上更正确，只说明它们的失败样本可能不同。

## 结论边界

本课只用一个 seed 的 GraphConv 和一个 seed 的 Random Forest 做诊断，且测试集在此前已被查看。因此结果用于理解误差模式与提出后续问题，不用于提出新的泛化性能或机制性结论。

## 自测问题

1. 为什么两种模型的预测和真实标签必须统一到同一尺度后才能比较逐分子误差？
2. `GraphConv − descriptor absolute error` 为正说明什么？
3. 若两个模型 top-10 错误几乎不重叠，可以得出什么、不能得出什么？
4. 为什么芳香环分组的误差差异只是一个假设线索？
