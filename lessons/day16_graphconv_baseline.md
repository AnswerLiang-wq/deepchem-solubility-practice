# DeepChem Day 16: 第一个 GraphConv 基线

Date: 2026-07-12

Day 15 的后端和图数据检查均通过后，今天只训练一个最小的 `GraphConvModel` 回归基线。暂时不做超参数搜索，也不把一次运行结果解释成最优性能。

运行：

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day16_graphconv_baseline.py
```

模型固定为：

- `GraphConvModel`；
- 两层图卷积，宽度 `[64, 64]`；
- dense layer 维度 `128`；
- dropout `0.0`；
- batch size `100`；
- 训练 `20` 个 epoch；
- scaffold split；
- 与 Day 8 相同的 normalization transformer。

本课重点是确认完整链路已经打通：

```text
SMILES -> ConvMol 图对象 -> GraphConvModel -> 预测 -> 原始标签尺度 MAE
```

## 结果阅读

重点查看 train、valid、test 三个 MAE，而不是只看 test MAE。若 train MAE 很低而 valid/test MAE 明显较高，说明模型可能已经过拟合；若三者都很高，则需要先检查训练是否充分、模型输入是否正确，再考虑调参。

## 与前面基线的比较原则

GraphConv 与 ECFP、RDKit descriptors 使用的表示不同，所以比较时应保持数据集、scaffold split、标签尺度和评价指标一致。比较结果用于理解表示和模型差异，不直接说明某一种方法在所有任务上更好。
