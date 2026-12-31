# ARPrompt text resources

The [supplement](Supplement.pdf) describes the attribute banks, class prompts and retrieval procedure. The release contains 2,347 candidate attributes and 2,450 teacher descriptions across 49 classes in ten datasets.

## Finding an attribute

1. Choose a dataset in [summary.csv](summary.csv). Look up its class names and IDs in [classes.csv](classes.csv).
2. Open the corresponding [JSON bank](candidate_pools). The entries in `attributes_by_class` follow the class lists. The `sorted_candidates` array contains the unique strings in retrieval order.
3. Use `task` and `attribute_id` together to join [class membership](class_pool.csv), [candidate text](attributes.csv) and [retrieval counts](retrieval_counts.csv). The array index in `sorted_candidates` is the zero-based `attribute_id` for that dataset.

Class IDs also start at zero. Positions in a class list or teacher list start at one. The `first30_aux` flag identifies entries in the auxiliary tensor. Retrieval uses the entire dataset bank.

## LC25000

The [LC25000 attribute bank](candidate_pools/lungcolon.json) contains 239 distinct descriptions. The [bilingual workbook](LC25000_attributes.xlsx) presents the two colon classes side by side and lists all five classes with their retrieval IDs. The [download package](LC25000_attributes.zip) includes the workbook, attribute table, JSON bank, token IDs and encoding checks.

| Tissue class | Attributes |
|---|---:|
| Colon adenocarcinoma | 50 |
| Colon benign tissue | 50 |
| Lung adenocarcinoma | 44 |
| Lung benign tissue | 45 |
| Lung squamous cell carcinoma | 50 |

BiomedCLIP produced 239 distinct token sequences and a 239 × 512 text feature matrix. The [encoding record](versions.json) documents the checks, text sources and model identifiers. LC25000 validation here covers the text bank and dataset split. No classification scores are reported for this bank.

## Prompts and models

- [Teacher descriptions](teacher_prompts.csv) follow the order of the [per-dataset JSON files](teacher_prompts). Each class has 50 descriptions.
- [Prompt inputs](model_prompts.csv) give each class scaffold, initialized tokens and suffix. The [token files](token_ids) store non-padding IDs. Pad on the right with zeros to length 256.
- [Model and source metadata](versions.json) include the local encoder revisions, source hashes and available generation records. Null denotes unavailable information. In the class table, `9817f3c` identifies the source code commit used to check those entries.
- [PyTorch reference functions](selection.py) implement bank construction, retrieval, aggregation, prompt assembly and teacher selection.

## Retrieval records

[Run metadata](runs.csv) and [coverage](coverage.csv) cover 54 all-class runs across nine datasets, with 16 and 64 shots and seeds 42, 1024 and 3407. [Verification](verification.csv) records comparisons against 27 saved 16-shot checkpoints. Each retrieval count measures how many images selected that candidate at any rank in the top five. The prefix diagnostics count images retrieving at least one candidate outside the union of the first 20 or 30 entries per class.

## Verification

From the `resources` directory, run `python -B verify.py` with standard Python 3. This checks the file hashes, reconstructs the ten banks and reconciles the retrieval tables. To check the teacher rows against the [BiomedCoOp source file](https://github.com/HealthX-Lab/BiomedCoOp/blob/23710b0b867e8cb4a5ea95b0ccbaa5e35203db0d/trainers/prompt_templates.py), run `python -B verify.py --upstream /path/to/prompt_templates.py`. The script reads the dictionary as literals without executing the file.

## Sources

1. [Koleilat et al. BiomedCoOp, CVPR 2025, p. 4](https://openaccess.thecvf.com/content/CVPR2025/papers/Koleilat_BiomedCoOp_Learning_to_Prompt_for_Biomedical_Vision-Language_Models_CVPR_2025_paper.pdf#page=4)
2. [BiomedCoOp class descriptions, commit 23710b0](https://github.com/HealthX-Lab/BiomedCoOp/blob/23710b0b867e8cb4a5ea95b0ccbaa5e35203db0d/trainers/prompt_templates.py)
3. [Microsoft BiomedCLIP model card](https://huggingface.co/microsoft/BiomedCLIP-PubMedBERT_256-vit_base_patch16_224)
