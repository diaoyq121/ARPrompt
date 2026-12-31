# ARPrompt

**Attribute Retrieval-Driven Prompt Tuning**

This repository provides the attribute banks, class descriptions, prompts and dataset splits used in ARPrompt. It covers 49 classes across ten source datasets and two additional datasets for transfer evaluation.

**Quick access** · [LC25000 v3](resources/lc25000_v3) · [Original workbook](ARPrompt_resources.xlsx) · [Text supplement](resources/Supplement.pdf) · [Dataset splits](splits/index.csv) · [Base and Novel classes](resources/classes.csv)

## LC25000 attribute update

[**Download v3**](resources/LC25000_attributes_v3.zip) · [JSON](resources/lc25000_v3/lungcolon.json) · [Bilingual workbook](resources/lc25000_v3/LC25000_attributes_v3.xlsx) · [Class and candidate IDs](resources/lc25000_v3/class_pool.csv) · [Token IDs](resources/lc25000_v3/token_ids.json)

The revised bank contains **239 distinct attributes**. Colon adenocarcinoma and benign colon tissue now have 50 distinct descriptions each, with no shared entries. Three benign lung descriptions now cover alveolar spaces, bronchiolar epithelium and septal capillaries.

For new experiments, use the v3 files together. The reported results and archived top-5 IDs use the [original 189-candidate bank](resources/candidate_pools/lungcolon.json). Both versions use the same dataset split.

## Text resources for the reported experiments

| Resource | Contents |
|---|---|
| [Attribute banks](resources/candidate_pools) · [CSV](resources/attributes.csv) | 2,297 candidates after exact deduplication within each dataset |
| [Per-class attribute lists](resources/class_pool.csv) | 2,350 ordered entries with candidate IDs and class membership |
| [Class descriptions](resources/teacher_prompts.csv) · [JSON](resources/teacher_prompts) | 50 teacher descriptions per class, 2,450 in total |
| [Prompt inputs](resources/model_prompts.csv) · [Token IDs](resources/token_ids) | Class scaffolds and the effective middle position |
| [Reference operations](resources/selection.py) · [Provenance](resources/versions.json) | Bank construction, top-5 retrieval, aggregation and teacher filtering |

Use `task` and `attribute_id` together to join the tables. Each dataset has its own attribute IDs. The [resource guide](resources/README.md) describes the sources, prompt construction and retrieval procedure. The `TAU` column in [summary.csv](resources/summary.csv) gives the teacher selection threshold.

## Dataset splits

Each file contains ordered `train`, `val` and `test` lists of `[relative_path, class_id, class_name]`. The [index](splits/index.csv) gives the image root and SHA-256 of each split. See [class counts](splits/class_counts.csv) and [transfer mappings](splits/transfer.csv). Obtain images separately from their respective providers.

| Dataset | Train | Val | Test | Attributes | Few-shot indices |
|---|---:|---:|---:|---|---|
| [BTMRI](splits/BTMRI/split_BTMRI.json) | 2854 | 1141 | 1717 | [JSON](resources/candidate_pools/btmri.json) | [JSON](splits/BTMRI/fewshot.json) |
| [BUSI](splits/BUSI/split_BUSI.json) | 389 | 155 | 236 | [JSON](resources/candidate_pools/busi.json) | [JSON](splits/BUSI/fewshot.json) |
| [CHMNIST](splits/CHMNIST/split_CHMNIST.json) | 2496 | 1000 | 1504 | [JSON](resources/candidate_pools/chmnist.json) | [JSON](splits/CHMNIST/fewshot.json) |
| [COVID_19](splits/COVID_19/split_COVID_19.json) | 10582 | 4232 | 6351 | [JSON](resources/candidate_pools/covid.json) | [JSON](splits/COVID_19/fewshot.json) |
| [CTKidney](splits/CTKidney/split_CTKidney.json) | 6221 | 2487 | 3738 | [JSON](resources/candidate_pools/ctkidney.json) | [JSON](splits/CTKidney/fewshot.json) |
| [KneeXray](splits/KneeXray/split_KneeXray.json) | 5778 | 826 | 1656 | [JSON](resources/candidate_pools/kneexray.json) | [JSON](splits/KneeXray/fewshot.json) |
| [Kvasir](splits/Kvasir/split_Kvasir.json) | 2000 | 800 | 1200 | [JSON](resources/candidate_pools/kvasir.json) | [JSON](splits/Kvasir/fewshot.json) |
| [LC25000 (LungColon)](splits/LungColon/split_LungColon.json) | 12500 | 5000 | 7500 | [v3](resources/lc25000_v3/lungcolon.json) · [Original](resources/candidate_pools/lungcolon.json) | [JSON](splits/LungColon/fewshot.json) |
| [OCTMNIST](splits/OCTMNIST/split_OCTMNIST.json) | 97476 | 10832 | 1000 | [JSON](resources/candidate_pools/octmnist.json) | [JSON](splits/OCTMNIST/fewshot.json) |
| [RETINA](splits/RETINA/split_RETINA.json) | 2108 | 841 | 1268 | [JSON](resources/candidate_pools/retina.json) | [JSON](splits/RETINA/fewshot.json) |
| [ODIR-5K (target)](splits/ODIR-5K/split_ODIR_single_label_ood_full.json) | 1846 | 738 | 1108 | — | — |
| [BDNeuro-MRI v7 (target)](splits/BDNeuro-MRI_v7/split_BDNEUROMRI_v7.json) | 4160 | 892 | 889 | — | — |

### Evaluation protocols

#### Few-shot sampling

Each `fewshot.json` stores zero-based indices into the training and validation lists for 1, 2, 4, 8, 16 and 64 shots per class and seeds 42, 1024 and 3407. BTMRI uses 16 validation images per class. The other datasets use up to four. BUSI participates in the all-class few-shot evaluation.

#### LC25000

We split the 1,246 reconstructed tissue tile groups from [LC25000-clean](https://github.com/GeorgeBatch/LC25000-clean/tree/main/kaggle) into 622 training, 250 validation and 374 test groups using seed 2026. All images from the same tile stay in one partition. The [group assignments](splits/LungColon/groups.csv) and [verification report](splits/LungColon/verification.json) document the split.

#### Cross-dataset evaluation

We train and select models on the source dataset, then evaluate on the target test split for [RETINA → ODIR-5K and BTMRI → BDNeuro-MRI v7](splits/transfer.csv). ODIR-5K uses individual eye images as the sampling unit. We retain an image when its label matches the patient's only positive code across the eight ODIR categories.

## Usage

Run from the repository root with Python 3. The checks require only the standard library. The optional reference tensor operations use PyTorch.

```bash
python -B scripts/verify.py
python -B scripts/export_fewshot.py lungcolon --shots 16 --seed 42 > lungcolon_16shot.json
```

The export keeps the full test set. To check filenames against local images, run `python -B scripts/verify.py --data-root /path/to/data`.

## Acknowledgments

The class descriptions come from [BiomedCoOp](https://github.com/HealthX-Lab/BiomedCoOp/blob/23710b0b867e8cb4a5ea95b0ccbaa5e35203db0d/trainers/prompt_templates.py). See its [MIT notice](licenses/BiomedCoOp-MIT.txt). The backbone is [Microsoft BiomedCLIP](https://huggingface.co/microsoft/BiomedCLIP-PubMedBERT_256-vit_base_patch16_224). Original dataset terms apply to the respective images.
