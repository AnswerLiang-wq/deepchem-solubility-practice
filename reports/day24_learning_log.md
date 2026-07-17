# DeepChem Day 24 Learning Log

Date: 2026-07-15

## Topic

在已有开发过程后冻结唯一的模型候选，并为未来独立带标签数据制定一次性、可审计的评估协议。

## Decision

下一次独立评估只携带：

```text
RDKitDescriptors + RandomForestRegressor (100 trees)
five seeds: 7, 21, 42, 99, 123
MAE on original log-solubility scale
```

不继续在历史 Delaney 划分上调 GraphConv，也不继续尝试线性融合权重。

## Evidence

- Day22 的五 seed 直接参考比较中，Descriptor RF 的 test MAE 为 `0.6888 ± 0.0082`，GraphConv 为 `1.2885 ± 0.0633`；
- Day23 的 validation-only 权重筛选选择了 Descriptor RF 端点，最佳内部融合仍更差；
- 当前 test 集已在早期学习中查看，且 validation 已参与 Day19，因此这些支持本地决策，而不是最终盲测声明。

## What I should remember

停止是实验设计的一部分。一个模型在当前开发数据上占优，并不允许无限次地在同一测试集上继续尝试。下一次可信结论必须来自单位一致、无重复、没有参与模型选择的独立带标签数据；若外部评估完成后要改模型，也应开始新的开发/验证周期。
