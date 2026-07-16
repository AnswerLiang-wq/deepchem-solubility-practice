# DeepChem Day 26 Learning Log

Date: 2026-07-15

## Topic

接收、审计公开独立溶解度数据，并在审计通过后执行 Day24 冻结 Descriptor RF 的一次性外部评估。

## Data provenance and endpoint

- 数据集：`OChemUnseen`；
- 仓库：Recherche Data Gouv，数据 DOI `10.57745/CZVZIA`；
- 原始文件：`OChemUnseen.csv`，文件 ID `156689`；
- 原始文件 MD5：`ea3fc03375dc330ddba5ecfebccddd53`，与仓库记录一致；
- 标签：热力学水溶解度 `log10(S)`，其中 `S` 的单位为 `mol/L`；
- 条件：pH `7 ± 1`，约 `300 K`；
- 本项目既往使用：未参与 Day1–25 的模型、特征、seed、超参数或融合权重选择。

`OChemUnseen` 是公开数据，因此“未使用”只限定于本学习项目的冻结流程，不表示该数据在原始论文或其他公开研究中从未出现。

## Audit result

- 原始 2251 条记录全部具有有限标签；
- 预先排除 1 条 RDKit 无法解析的 SMILES；
- 按 InChIKey 第一段识别连接结构，排除 42 个外部重复组中的全部 93 条记录；
- 再排除与全部 Delaney 数据重叠的 80 个连接结构；
- 得到 2077 条唯一、可解析、与 Delaney 连接结构不重叠的外部记录；
- 审计状态：`pass_with_endpoint_shift_caveat`，允许执行一次冻结评估。

所有排除规则都在预测前确定，没有根据标签大小或模型误差删样本。

## Frozen evaluation result

| Seed | External MAE |
| ---: | ---: |
| 7 | 1.0823 |
| 21 | 1.0714 |
| 42 | 1.0794 |
| 99 | 1.0818 |
| 123 | 1.0816 |

- 五 seed 平均外部 MAE：`1.0793 ± 0.0045`；
- 范围：`1.0714–1.0823`；
- 五 seed 平均预测的 MAE：`1.0765`；
- 平均有符号误差：`-0.1477`，整体上有轻度低估 logS 的倾向。

外部预测数据集只含 RDKit descriptor 与 DeepChem 自动生成的零值 `y/w` 占位数组；实测外部标签没有进入标签变换器、特征处理、训练或预测，仅在五组预测完成后用于计算残差与 MAE。

## Interpretation

Day26 是一次跨数据来源、化学空间与实验条件的 transportability evaluation。OChemUnseen 是 pH 7 ± 1 的热力学溶解度，而 ESOL 没有统一 pH 且混合离子化状态，因此外部 MAE 不能与历史 Delaney MAE当作完全同条件分数直接排名。

很小的 seed 标准差说明冻结 Random Forest 在“训练随机性”这一维度上稳定；它不能覆盖实验测量不确定性、分布偏移或单分子预测风险。

## Decision after scoring

`OChemUnseen` 现已被消费为评估数据。可以继续做不改变模型的描述性误差分析，但不能依据这些标签修改 descriptor、树数量、seed、筛选规则或融合方案后，仍把同一数据集称为独立外部验证。

如要改进模型，应开启新的开发/验证周期，并预留另一个未来、未查看标签的外部评估集。
