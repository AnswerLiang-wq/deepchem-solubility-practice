# DeepChem Day 23：只用验证集筛选预测集成权重

Date: 2026-07-15

## 为什么是这一课？

Day22 说明 GraphConv 与 Descriptor RF 并非总在同一批分子上失败。一个合理的后续假设是：把两个预测融合，是否能减少各自的错误？

但“难例不同”不等于“平均预测一定更好”。融合权重必须用 validation 数据选择，不能在 test 集上反复试权重后再声称结果是泛化性能。

## 本课的预测规则

对每个分子：

```text
ensemble prediction = w × Descriptor RF prediction + (1 − w) × GraphConv prediction
```

其中 `w` 是 Descriptor RF 的权重。预先只考察：

```text
w ∈ {0.00, 0.25, 0.50, 0.75, 1.00}
```

- `w = 0.00`：GraphConv 单模型；
- `w = 1.00`：Descriptor RF 单模型；
- 中间值：线性融合。

保留两个端点很重要：若最优值是 `1.00`，结论应是“这组预先设定的融合没有优于 Descriptor RF”，而不是因为已经做了集成实验就强行选择平均模型。

## 实验控制与选择规则

固定：同一 Delaney scaffold split、相同的训练/验证数据、原始 log-solubility 尺度、GraphConv `dropout=0.2` 与其余模型配置、RDKitDescriptors + 100-tree Random Forest。

重复：五个匹配 seed `7, 21, 42, 99, 123`。

只改变：预先声明的权重 `w` 与模型训练随机性。

选择规则：选择五个 seed 的**平均 validation MAE 最低**的权重。端点和内部权重一视同仁。脚本不会计算 test prediction 或 test MAE。

## 运行

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day23_validation_ensemble_screen.py
```

输出：

```text
DeepChem/reports/day23_validation_ensemble_screen.json
DeepChem/reports/day23_validation_ensemble_screen_report.md
```

## 解释边界

这比“在测试集上试很多种权重”更符合模型选择流程，但当前 validation 集曾在 Day19 用于 dropout 筛选，当前 test 集也已在早期课程中查看过。因此本课是练习正确的选择逻辑，不是一个严格、全新的超参数搜索或未见测试集声明。

即使中间权重在 validation MAE 最低，也只是一个暂定候选。下一步需要在事先界定的独立数据上检验；在本项目里，若查看旧 test 集，也只能称为 post-selection reference evaluation。

## 自测问题

1. 为什么候选权重中必须包含 `w=0` 和 `w=1`，而不是只比较若干“真正的融合”权重？
2. 如果 `w=1` 的平均 validation MAE 最低，Day23 的正确结论是什么？这和 Day22 的“存在不同难例”是否矛盾？
3. 为什么在 test 集上选择最优权重会造成数据泄漏？
4. 为什么即使 Day23 的内部权重胜出，它也仍只是暂定候选？
