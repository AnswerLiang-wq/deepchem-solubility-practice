# DeepChem Day 19: 用验证集做小范围 GraphConv 调参

Date: 2026-07-14

## 本课目标

学习在不触碰测试集的前提下，用验证集选择一个超参数。Day19 只研究 dropout，避免同时改变多项设置后无法解释结果变化的原因。

## 固定与变化

固定：

- Delaney/ESOL、`GraphConv`、scaffold split、`NormalizationTransformer`；
- 两层 `[64, 64]` 图卷积、128 维 dense layer；
- learning rate `0.001`、batch size `100`、20 epochs；
- seed `7` 与 `42`；
- 原始 log-solubility 尺度 MAE。

只变化：

```text
dropout = 0.0, 0.1, 0.2
```

每个候选配置使用两个 seed，并以平均 validation MAE 选择配置。

## 为什么不在这里看测试集

测试集应在模型选择完成后才用于最后评估。如果每试一个 dropout 就查看 test MAE，再按 test MAE 选配置，测试集就变成了验证集，最终分数会偏乐观。

注意：本学习项目此前已经查看过 test MAE，因此这里是在练习正确流程，并不构成严格意义上的未见测试集实验。

## 运行

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day19_graphconv_validation_tuning.py
```

输出：

```text
DeepChem/reports/day19_graphconv_validation_tuning.json
DeepChem/reports/day19_graphconv_validation_tuning_report.md
```

## 如何解读

1. 先选 validation MAE 均值最低的 dropout。
2. 同时看标准差：若均值差小于波动，不应过度解读候选间排名。
3. 不以 train MAE 最低作为选择标准；它通常只说明训练集拟合得更紧。
4. 选中的配置留到下一课再做最终 test 评估与重复性检查。

## 自测问题

1. 为什么本课只调 dropout，而不同时调层数、学习率和 batch size？
2. 为什么不能选择 test MAE 最低的 dropout？
3. validation MAE 均值差很小、标准差却很大时，应如何解释？
4. Day19 选出的 dropout 可以立刻宣称为“最佳超参数”吗？为什么？
