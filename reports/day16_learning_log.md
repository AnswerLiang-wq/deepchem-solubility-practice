# DeepChem Day 16 Learning Log

Date: 2026-07-14

## Topic

第一个 GraphConv 图神经网络回归基线。

## Preconditions

| Check | Result |
| --- | --- |
| Graph data check | passed |
| TensorFlow | 2.15.0 |
| GraphConvModel import | passed |
| Training | completed |

## Model discipline

本次只训练一个固定配置的最小基线：两层 `[64, 64]` 图卷积、128 维 dense layer、20 epochs、scaffold split、random seed 7。没有进行超参数搜索。

## Result

具体 train/valid/test MAE 记录在：

```text
DeepChem/reports/day16_graphconv_baseline.json
```

本次运行结果：

| Split | MAE |
| --- | ---: |
| Train | 1.0351 |
| Valid | 1.2378 |
| Test | 1.2901 |

当前 test MAE 略低于此前 ECFP 基线（约 1.3333），但仍明显高于 RDKit descriptor 基线（约 0.6885）。这个现象只能说明在当前数据、split、训练轮数和配置下，GraphConv 基线在本次运行中略优于 ECFP 基线，仍未超过 descriptor 基线，不能据此作普遍结论。

## What I should remember

GraphConv 的输入不是固定长度指纹，而是 `ConvMol` 图结构。训练时 DeepChem 会把一个 batch 中的多个分子图 agglomerate 成模型可消费的输入；评价时再把预测结果还原到原始 log-solubility 标签尺度。结果 JSON 中的逐分子真实值和预测值也已统一为这一尺度。
