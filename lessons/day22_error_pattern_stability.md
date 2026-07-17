# DeepChem Day 22：错误模式跨随机种子的稳定性

Date: 2026-07-14

## 本课问题

Day21 的 seed 7 诊断发现：GraphConv 和 Descriptor Random Forest 的 top-10 最大误差分子只重叠 2 个。这是一个有趣线索，但不能马上说“两个模型稳定地在不同分子上失败”。

Day22 将这个问题改写成可检验的问题：

```text
当只改变随机 seed 时，两个模型的逐分子误差方向和 top-10 难例集合是否仍然呈现相似模式？
```

## 实验控制

固定：

- Delaney/ESOL 的同一 scaffold split 与同一测试分子顺序；
- 原始 log-solubility 标签尺度；
- GraphConv：两层 `[64, 64]`、dropout `0.2`、20 epochs；
- RDKitDescriptors + 100-tree Random Forest。

改变：五个匹配随机 seed：`7, 21, 42, 99, 123`。

每个 seed 训练一对模型。这样，seed 不是“另一个混杂变量”，而是我们要测量的训练随机性来源。

## 两层稳定性检查

### 1. 逐分子胜负是否稳定？

对每个测试分子和每个 seed，计算：

```text
GraphConv absolute error − descriptor RF absolute error
```

- 负值：该 seed 下 GraphConv 误差更低；
- 正值：该 seed 下 Descriptor RF 误差更低。

如果一个分子在至少 4/5 个 seed 中由同一模型取得更低误差，脚本将其标为“稳定方向”。这是描述性规则，帮助找出值得进一步看的分子；它不是显著性检验。

### 2. top-10 难例集合是否稳定？

只看“GraphConv 与 Descriptor RF 的 top-10 重叠低”还不够。还需要问：

- GraphConv 自己的 top-10 难例，在不同 seed 间是否相似？
- Descriptor RF 自己的 top-10 难例，在不同 seed 间是否相似？
- 在同一 seed 下，两模型之间的 top-10 重叠是否一直较低？

若某模型自己的 top-10 集合也很不稳定，Day21 的低重叠可能主要来自训练随机性。只有把“模型内部稳定性”与“模型之间差异”同时放进来，解释才站得住。

## 运行

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day22_error_pattern_stability.py
```

输出：

```text
DeepChem/reports/day22_error_pattern_stability.json
DeepChem/reports/day22_error_pattern_stability_report.md
```

## 解释边界

这个实验重复了模型训练，却没有产生新的独立测试集；而当前测试集在 Day16–21 已被查看。因此它是 post-selection reference diagnostic，不是严格的盲测泛化性能评估。

即使错误模式跨 seed 稳定，也只能说明：在这个数据集、这个 scaffold split、这些固定模型配置下，模型有不同的易错分子。它不能单独证明化学机制，也不能证明把两种模型集成后一定更好。

## 自测问题

1. 为什么“GraphConv 内部 top-10 的跨 seed 重叠”是解释两模型 top-10 低重叠的必要对照？
2. 某分子在 5 个 seed 中有 4 次 `GraphConv − descriptor` 绝对误差为正，说明什么？为什么它仍不是显著性结论？
3. 若两模型之间的 top-10 重叠低，但 GraphConv 自己的跨-seed top-10 重叠也很低，应如何解释？
4. 即使 Day22 发现稳定的不同难例，为什么还不能直接训练一个测试集上的集成模型并宣称它泛化更好？
