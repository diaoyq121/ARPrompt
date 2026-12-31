# LC25000 属性池 v3

本版对应工作区 `trainers/attr_prompt.py` 中的 `BIOMEDCOOP_ATTR`。修订范围为两个结肠类和肺良性组织的三条描述。三个肺部类别仍各有 44、45、50 条。新实验用的五类文本共 239 条，按完整字符串去重后仍为 239 条。

| 类别 | 条数 | 本次变更 |
|---|---:|---|
| colon adenocarcinoma | 50 | 采用结肠 v2 的 50 条腺癌描述 |
| colon benign tissue | 50 | 采用结肠 v2 的 50 条良性描述 |
| lung adenocarcinoma | 44 | 沿用 |
| lung benign tissue | 45 | 第 1、21、36 条改写为肺部形态，其余 42 条沿用 |
| lung squamous cell carcinoma | 50 | 沿用 |

## 文本与来源

两组结肠描述由项目此前的 v2 中英对照稿合入，保留顺序及各自的 5 个维度，每个维度 10 条。核对术语时参考了 [Fleming 等的结直肠癌病理综述](https://pmc.ncbi.nlm.nih.gov/articles/PMC3418538/) 和 [SIU 结肠黏膜图谱](https://histology.siu.edu/erg/GI183b.htm)。去除维度、大小写、空格和标点差异后，100 条正文仍各不相同。

肺良性组织的三条修订沿用原列表位置，使用 `Pulmonary_Architecture` 前缀。第 1 条描述相邻肺泡和薄隔，第 21 条描述终末细支气管上皮，第 36 条描述肺泡隔内的毛细血管。术语参考 [SIU 呼吸系统组织学](https://histology.siu.edu/crr/rsguide.htm) 和 [Duke 肺组织切片指南](https://histology.oit.duke.edu/NormalBody/Respiratory/Respiratory_wExamples.html)。这三条英文描述由 OpenAI Codex 在本次修订中撰写。修订时未使用数据集图像或测试结果筛选文本。候选描述尚未经病理医师独立核审。本次未系统复审其他肺部属性。

## 文件与核验

- [中英文工作簿](LC25000_attributes_v3.xlsx) 包含三条肺部修订、50 组结肠中英对照和全部英文输入。
- [模型属性池](lungcolon.json) 保存五类有序列表及 `sorted_candidates`，后者按训练器的 `sorted(set(...))` 规则生成。
- [属性编号表](class_pool.csv) 中 `source_position` 从 1 开始，`attribute_id` 从 0 开始。`changed` 标注相对最初 189 条检索池所对应的类内位置是否改动。`revised_zh` 仅供核阅。
- [词元编号](token_ids.json) 按新候选顺序保存，已去掉右侧零填充。本地 BiomedCLIP 分词后得到 239 条不同序列，最长 22 个词元，输入长度为 256。离线文本编码得到 239 × 512 的向量矩阵，所有向量均非零且数值有限。详见[检查结果](audit.json)。

## 实验版本

通过当前项目的训练入口新建 LungColon 模型时会重新编码本版属性。原有历史快照、检索记录、图 9 和已报告的准确率对应各自的旧库。旧检索编号和旧模型的属性特征缓冲区不能直接套用到 v3。复查旧实验时使用对应归档中的 `attr_prompt.py`。新实验需使用新的输出目录。本版仅核验了文本和编码，尚未重训或测量分类准确率。
