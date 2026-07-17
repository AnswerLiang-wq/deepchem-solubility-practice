# DeepChem Day 26：独立数据接收、审计与冻结外部评估

Date: 2026-07-15

## 本课目标

Day24–25 已冻结唯一候选：`RDKitDescriptors + Random Forest (100 trees)`。Day26 不再选择模型，而是完成一次完整的外部评估流程：

```text
公开来源核实 → 原始文件校验 → 标签/条件检查 → 结构去重 → 审计决策 → 一次性冻结评估
```

只有审计先通过，模型才可以读取外部结构并评分。

## 外部数据来源

本课使用 `OChemUnseen.csv`：

- 数据仓库：Recherche Data Gouv；
- 数据 DOI：`10.57745/CZVZIA`；
- 仓库文件 ID：`156689`；
- 原始记录：2,251 条；
- 相关论文：Llompart et al., *Scientific Data* (2024)，DOI `10.1038/s41597-024-03105-6`；
- 仓库说明：经整理、与 AqSolDB 正交的 OChem 溶解度数据；
- 许可：Etalab Open Licence 2.0。

原始 CSV 的 MD5 与仓库记录完全一致：

```text
ea3fc03375dc330ddba5ecfebccddd53
```

## 标签单位和实验条件

标签是热力学水溶解度：

```text
log10(S), S 的单位为 mol/L
pH 7 ± 1
约 300 K
```

它与 ESOL 使用相同的广义水溶解度属性、十进制摩尔尺度和接近室温的条件，但不是完全相同的实验端点：ESOL 同时包含离子化与非离子化化合物的测量，也没有统一的 pH 条件。

因此 Day26 回答的是：

```text
冻结模型能否迁移到另一个数据源、化学空间和较明确的 pH 条件？
```

而不是“在完全相同实验协议下重复一次 ESOL”。

## 审计规则

在查看任何模型预测前：

1. 校验原始文件 MD5 和必需列；
2. 检查所有标签是否为有限数值；
3. 用 RDKit 解析 SMILES；
4. 以 InChIKey 第一段作为保守连接结构标识；
5. 排除外部集中的重复连接结构组；
6. 排除与全部 Delaney 数据连接结构重叠的分子；
7. 不根据标签大小或模型误差删除样本。

最终得到的标准 CSV 至少包含：

```text
smiles,measured_log_solubility
```

同时保留 DOI、单位、条件、规范 SMILES、InChIKey、连接结构标识与 Murcko scaffold，便于复核。

## 冻结评估规则

- 只合并历史 train + validation 作为开发数据；
- 历史 Delaney test 不加入训练；
- 标签变换器只在历史开发标签上拟合；
- 固定五个 seed：`7, 21, 42, 99, 123`；
- 固定 100 棵树与既有 descriptor 清理规则；
- 外部标签仅用于一次性计算原始 logS 尺度 MAE。

评估完成后，`OChemUnseen` 就被视为已经消费的评估集。不能根据其结果继续调参后仍声称是独立验证。

## 本次实际审计结果

- 原始记录：`2251`；
- 有限数值标签：`2251`；
- RDKit 可解析结构：`2250`，预先排除 `1` 条不可解析记录；
- 外部重复连接结构：`42` 组，共预先排除 `93` 条记录；
- 与全部 Delaney 数据连接结构重叠：预先排除 `80` 条记录；
- 最终外部评估集：`2077` 个唯一连接结构；
- 剩余 Delaney 连接结构重叠：`0`；
- 审计结论：`pass_with_endpoint_shift_caveat`。

这里的“此前未参与模型选择”专指本学习项目的 Day1–25：在冻结 Descriptor RF 之前，我们没有读取或使用 `OChemUnseen`。它是公开数据，不能据此声称它从未被原始论文或其他研究使用过。

## 一次性冻结评估结果

| Seed | 外部 MAE |
| ---: | ---: |
| 7 | 1.0823 |
| 21 | 1.0714 |
| 42 | 1.0794 |
| 99 | 1.0818 |
| 123 | 1.0816 |

- 五 seed 外部 MAE：`1.0793 ± 0.0045`（样本标准差）；
- 范围：`1.0714–1.0823`；
- 五 seed 平均预测的描述性 MAE：`1.0765`；
- 平均有符号误差（预测值 − 实测值）：`-0.1477`。

这个外部 MAE 高于历史 Delaney reference MAE，但两组数据的来源、化学空间和 pH 条件不同，不能把两个数字当作同一排行榜上的模型对决。合理结论是：冻结 Descriptor RF 在这次跨来源、跨条件迁移中仍有约 `1.08 logS` 的平均绝对误差，并出现少数很大的个体误差。

五 seed 间 MAE 很接近，只说明 Random Forest 拟合随机性对总体分数的影响较小；它不代表测定误差小、数据分布偏移小，也不保证任一单分子预测可靠。

## 运行顺序

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day26_external_data_audit.py
python DeepChem/notebooks/day26_frozen_external_evaluation.py
```

## 自测问题

1. 为什么用连接结构 InChIKey 排除 80 个 Delaney 重叠分子，比只比较原始 SMILES 更保守？
2. 为什么 Day26 的外部 MAE应解释为“迁移表现”，而不是与历史 Delaney MAE直接组成排行榜？
3. 为什么可以在评分后分析最大误差，却不能根据这些误差修改模型并继续称其为独立评估？
4. 五个 seed 的 MAE 标准差可以说明什么，不能说明什么？
