# DeepChem Day 17: GraphConv 重复性检查

Date: 2026-07-14

## 本课问题

Day16 的一次 GraphConv 训练得到一个 test MAE，但一次结果不足以说明模型的典型表现。本课只改变随机种子，测量这个固定 GraphConv 设置会波动多少。

## 固定与改变的内容

固定：

- Delaney/ESOL 数据集；
- `GraphConv` / `ConvMol` 图表示；
- scaffold split；
- `NormalizationTransformer`；
- 两层 `[64, 64]` 图卷积、128 维 dense layer；
- 20 epochs、batch size 100、learning rate 0.001；
- 原始 log-solubility 尺度上的 MAE。

只改变：

```text
seed = 7, 21, 42, 99, 123
```

每个 seed 都用独立的临时模型目录，避免残留 checkpoint 影响下一次训练。

## 运行

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day17_graphconv_reproducibility.py
```

生成：

```text
DeepChem/reports/day17_graphconv_reproducibility.json
DeepChem/reports/day17_graphconv_reproducibility_report.md
```

## 如何读结果

重点不是五次结果中最小的 test MAE，而是：

- test MAE 的均值：这个配置的典型表现；
- sample standard deviation：该表现对随机初始化和训练顺序的敏感程度；
- train/test MAE gap：训练拟合与新 scaffold 泛化之间的差距。

如果单次优异结果落在平均值之外，而标准差并不小，就不能把它当成模型已经稳定变好的证据。

## 与 Day16 的关系

```text
Day16：证明 GraphConv 端到端链路能训练并产生可解释的 MAE。
Day17：证明（或否定）Day16 单次 MAE 是否有代表性。
```

本课结束后，才适合将 GraphConv 的“均值 ± 波动”与 ECFP、RDKit descriptor 基线比较。若要作严格比较，这些基线也应重复多次，而不是只比较各自最优的一次。

## 自测问题

1. 为什么本课不能同时改变 split 和 seed？
2. 为什么应报告均值和标准差，而不是报告五次中最低的 MAE？
3. 独立临时模型目录解决了什么潜在问题？
4. 若 test MAE 标准差很大，下一步应先做什么？
