# LC25000 属性池 v3

LC25000 的五个类别共包含 239 条不同的英文属性描述。模型使用含维度前缀的英文文本，中文释义供对照阅读。

| 类别 | 英文类名 | 属性数 |
|---|---|---:|
| 结肠腺癌 | colon adenocarcinoma | 50 |
| 结肠良性组织 | colon benign tissue | 50 |
| 肺腺癌 | lung adenocarcinoma | 44 |
| 肺良性组织 | lung benign tissue | 45 |
| 肺鳞状细胞癌 | lung squamous cell carcinoma | 50 |

## 文件与使用方法

- [中英文工作簿](LC25000_attributes_v3.xlsx) 提供结肠组织的 50 组对照、肺良性组织示例及五类完整英文输入。
- [模型属性池](lungcolon.json) 的 `attributes_by_class` 按类别保存有序列表。`sorted_candidates` 按完整字符串去重排序，供检索使用。
- [属性编号表](class_pool.csv) 中的 `source_position` 表示类内位置，从 1 开始。`attribute_id` 对应 `sorted_candidates` 的下标，从 0 开始。
- [词元编号](token_ids.json) 与候选列表顺序一致。输入 BiomedCLIP 时，在序列右侧补零至 256 个词元。

## 文本来源

两类结肠组织均从腺体结构、细胞核形态、间质反应、胞质特征和生长模式五个维度描述，每个维度 10 条。术语参考 [Fleming 等的结直肠癌病理综述](https://pmc.ncbi.nlm.nih.gov/articles/PMC3418538/) 和 [SIU 结肠黏膜图谱](https://histology.siu.edu/erg/GI183b.htm)。

肺良性组织的 `Pulmonary_Architecture` 条目描述肺泡腔、终末细支气管上皮和肺泡隔内的毛细血管。术语参考 [SIU 呼吸系统组织学](https://histology.siu.edu/crr/rsguide.htm) 和 [Duke 肺组织切片指南](https://histology.oit.duke.edu/NormalBody/Respiratory/Respiratory_wExamples.html)。

两类结肠描述和上述肺部结构描述由 OpenAI Codex 起草，未使用数据集图像或测试结果筛选。这些候选描述尚未经病理医师独立核审。

## 编码与实验记录

BiomedCLIP 分词得到 239 条互异序列，最长 22 个词元。文本编码矩阵的形状为 239 × 512。详见[编码核验记录](audit.json)。

论文报告的 LC25000 分类结果和 Top-5 检索记录对应 189 条属性的实验库。各属性库的检索编号按库内顺序定义。
