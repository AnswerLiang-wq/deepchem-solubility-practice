# DeepChem Day 20: 验证集选择后的 GraphConv 参考评估

Date: 2026-07-14

## 本课目标

Day19 只用 validation MAE 把 dropout `0.2` 选为暂定候选。Day20 将该候选用五个 seed 重新训练，并和 Day17 的 dropout `0.0` 基线逐 seed 配对比较。

## 为什么采用配对比较

每个 seed 都有一个 dropout `0.0` 与一个 dropout `0.2` 的结果。比较同一个 seed 的差值：

```text
selected test MAE − baseline test MAE
```

负值表示 dropout `0.2` 在该 seed 下更好。配对可以减少不同随机初始化之间的干扰，使问题聚焦于“改变 dropout 后发生了什么”。

## 解释边界

Day19 的选择没有使用 test MAE，符合调参流程。但本学习项目更早的 Day16–18 已查看过 test 结果，所以 Day20 是 post-selection reference evaluation，而不应被写作严格的未见测试集性能。

## 运行

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day20_graphconv_post_selection_evaluation.py
```

输出：

```text
DeepChem/reports/day20_graphconv_post_selection_evaluation.json
DeepChem/reports/day20_graphconv_post_selection_evaluation_report.md
```

## 如何解释

1. 看平均配对差值的方向：负值才是所选 dropout 的平均改进。
2. 看配对差值的标准差：若平均差异远小于波动，证据不足以说明稳定改进。
3. 看多少个 seed 实际改进：不是统计显著性检验，但能帮助判断结果是否一致。
4. 结合 Day19：验证集优势本来就很小，因此不能在 Day20 强行解读微小 test 差异。

## 自测问题

1. 为什么用相同 seed 配对，而不是只比较两个 test MAE 均值？
2. 配对差值为负代表什么？
3. 哪两类证据会使你拒绝“dropout 0.2 稳定改进”的说法？
4. 为什么 Day20 仍不能称为严格未见测试集评估？
