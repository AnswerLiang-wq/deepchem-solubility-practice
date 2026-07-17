# DeepChem Day 15 Learning Log

Date: 2026-07-12

## Topic

GNN 后端与图数据检查。

## Goal

在 GraphConv 正式训练之前，确认图数据结构正确，并确认当前环境是否具备可用的 GNN 后端。

## Initial result

| Check | Result |
| --- | --- |
| DeepChem | 2.8.0 |
| RDKit | available |
| TensorFlow | not available at first check |
| PyTorch | not available at first check |
| PyTorch Geometric | not available at first check |
| DGL | not available at first check |
| JAX | not available at first check |
| GraphConvModel | unavailable because TensorFlow import fails |
| Graph data check | passed for train/valid/test |
| Formal GNN training | not started |

## What I learned

图数据检查和后端检查是两条独立链路。当前环境已经能使用 `MolGraphConvFeaturizer` 生成图对象，但 DeepChem 的 `GraphConvModel` 仍需要可导入的 TensorFlow 后端。

本课脚本进一步确认：使用 `featurizer="GraphConv"` 加载 Delaney/ESOL 时，DeepChem 返回 `ConvMol` 对象，而不是 Day 4 中 `MolGraphConvFeaturizer(use_edges=True)` 返回的 `GraphData`。三个 split 的 `X/y/w/ids` 对齐、节点特征和 degree-bucket 邻接结构检查均通过。

## Decision rule

只有当：

```text
all_splits_ok == true
backend_ready_for_graphconv == true
```

才开始下一步训练。当前先不把后端缺失误判为数据问题。

## Initial gate before backend installation

```text
graph_data_ready = true
backend_ready_for_graphconv = false
training_ready = false
```

随后在获得环境许可后安装了 TensorFlow 2.15.0，并重新运行检查：

```text
graph_data_ready = true
backend_ready_for_graphconv = true
training_ready = true
```

因此已进入 Day 16 的 GraphConv 基线训练。
