# DeepChem Day 15: GNN 后端与图数据检查

Date: 2026-07-12

## 本课目标

在正式训练图神经网络之前，分别回答两个问题：

1. 当前环境能否导入图模型所需的深度学习后端？
2. Delaney/ESOL 的图数据是否在节点、边、特征、标签和数据划分层面结构正确？

这两个问题要分开检查。图对象生成成功，并不等于 GNN 模型已经可以训练。

## 运行

```bash
conda activate deepchem-practice
python DeepChem/notebooks/day15_gnn_backend_graph_check.py
```

输出文件：

```text
DeepChem/reports/day15_gnn_backend_graph_check.json
```

## 检查内容

### 后端

脚本检查 TensorFlow、PyTorch、PyTorch Geometric、DGL 和 JAX 是否可导入，并单独检查 `deepchem.models.graph_models.GraphConvModel` 是否可用。当前学习轨道选择 DeepChem 的 `GraphConvModel` 作为第一个 GNN，因此 TensorFlow 是本课后续训练的关键依赖。

### 图数据

使用与前面相同的 Delaney/ESOL 数据集、scaffold split 和 normalization transformer，但将 featurizer 改为 `GraphConv`。对每个 split 检查：

- `X`、`y`、`w`、`ids` 的样本数是否一致；
- 每个样本是否是图数据对象；
- 节点特征行数是否等于节点数；
- `edge_index` 是否为 `2 × 边数`；
- 边特征行数是否等于边数；
- 边索引是否落在合法节点范围；
- 节点和边特征是否包含 NaN 或无穷值；
- 节点特征维度、边特征维度在 split 内是否一致。

## 结果解释

`graph_data_ready` 和 `training_ready` 不是同一个概念：

```text
graph_data_ready = 图对象及数据划分通过结构检查
training_ready   = graph_data_ready 且 GraphConv 后端可导入
```

只有 `training_ready: true` 时，才进入下一课的正式训练。若后端检查失败，不应把它解释成图数据错误。

## 关键概念

### 节点和边

分子图中，原子通常对应节点，化学键对应边。一个分子有多少个原子，节点数就可能是多少；因此不同分子的图大小可以不同。这正是图数据不能简单看成固定二维矩阵的原因。

### `edge_index`

`edge_index` 通常保存形状为 `2 × E` 的整数索引矩阵：第一行和第二行分别给出每条边的起点和终点。分子图常以有向边形式存储一条化学键的两个方向，所以边数可能是化学键数的两倍。

### 为什么先检查再训练

GNN 训练失败时，原因可能来自三个层面：后端未安装、图对象字段或维度不对、模型参数或训练代码不对。先做分层检查，可以把排错范围缩小。

## 课后问题

1. 为什么图对象生成成功不代表 GNN 可以训练？
2. 为什么要同时检查 `X/y/w/ids`？
3. `edge_index` 的索引越界会造成什么问题？
4. 为什么不同分子允许有不同的节点数，但节点特征维度仍应一致？

## 完成标准

- 检查脚本可以运行并生成 JSON；
- 后端状态和图数据状态被分开记录；
- 三个 scaffold split 的图结构检查结果可追溯；
- 只有在后端就绪后才开始 GraphConv 基线训练。
