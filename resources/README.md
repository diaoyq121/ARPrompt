# ARPrompt | Text resources and retrieval

Start with [Supplement.pdf](Supplement.pdf). S1 gives the resource inventories and provenance, S2 describes the actual prompts and teacher selection, and S3 presents retrieval and a coverage check. The release covers the archived Full 16-shot and 64-shot all-class runs for ten datasets and three seeds. It contains text and numerical records only. No images, patient identifiers or model weights are required for the supplied checks.

## LC25000 versions

Use the [v3 bank](lc25000_v3/lungcolon.json) and its [class table](lc25000_v3/class_pool.csv) for new experiments. The `attributes_by_class` field contains the five ordered lists. The index of each string in `sorted_candidates` is its zero-based ID in the [v3 token file](lc25000_v3/token_ids.json). Rebuild the text embeddings when switching versions.

The tables below and the supplement describe the [original bank](candidate_pools/lungcolon.json) used for the reported experiments.

## Reading the release

| Question | Files |
|---|---|
| What were the classes and bank sizes? | summary.csv and classes.csv. The class labels follow the dataset integer IDs. The Base/Novel column is provided for reference. |
| Which attributes were available? | candidate_pools/*.json contains the exact archived lists, including their original within-class order and sorted retrieval IDs. class_pool.csv maps each occurrence to a candidate. attributes.csv gives the full strings, sharing and memberships. |
| What went into the text encoder? | teacher_prompts/*.json and teacher_prompts.csv contain the ordered teacher descriptions. model_prompts.csv gives each literal class scaffold, initialized tokens and suffix. token_ids/*.json stores non-padding IDs. Pad on the right with zeros to length 256. |
| Which models and source files? | versions.json supplies model identifiers, offline verification revisions and hashes. Null means the information was unavailable. The published class query is in S2. runs.csv gives archived hashes, with local paths omitted. |
| What was selected? | selection.py contains compact PyTorch reference functions matching the archived bank, prompt and selection operations. coverage.csv gives the summary of each unperturbed test run. retrieval_counts.csv counts images retrieving each ID at any rank, including zero counts. |
| How were the results checked? | verification.csv records the offline comparison with 30 saved 16-shot checkpoints. lc25000_16shot_top5.csv supplies ranked IDs for 7,500 test indices per seed. Each seed refers to the same held-out split. |

Join by task and attribute_id. Class IDs, attribute IDs and test indices start at zero. Original list positions, template positions and ranks start at one. No single candidate bank is pooled across datasets. The field first30_aux marks the separate auxiliary tensor. The coverage diagnostics outside the first 20 and 30 count images with a retrieved item outside the union of those prefixes across all class lists. They do not change the candidates.

## Reproduce the table checks

Run `python verify.py` from the extracted folder with standard Python 3. This checks all file hashes, reconstructs the banks, reconciles 60 sets of frequencies and independently recomputes the LC25000 16-shot coverage table from the released IDs. To compare all 2,450 inherited teacher rows with their source, download the exact file in reference 2 and run `python verify.py --upstream /path/to/prompt_templates.py`. The script reads the dictionary as literals without executing the downloaded file.

The checks do not rerun training, verify clinical accuracy or reconstruct the original generation process. The source column of classes.csv records comparison with an earlier dictionary snapshot. The identifier 9817f3c refers to a code revision.

## Sources

1. [Koleilat et al. BiomedCoOp, CVPR 2025, p. 4](https://openaccess.thecvf.com/content/CVPR2025/papers/Koleilat_BiomedCoOp_Learning_to_Prompt_for_Biomedical_Vision-Language_Models_CVPR_2025_paper.pdf#page=4)
2. [BiomedCoOp class descriptions, commit 23710b0](https://github.com/HealthX-Lab/BiomedCoOp/blob/23710b0b867e8cb4a5ea95b0ccbaa5e35203db0d/trainers/prompt_templates.py)
3. [Microsoft BiomedCLIP model card](https://huggingface.co/microsoft/BiomedCLIP-PubMedBERT_256-vit_base_patch16_224)
