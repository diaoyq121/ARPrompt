"""Compact reference for the Full text-bank operations. No model training, LLM or network call.
Inputs are encoded tensors. This reference follows the archived biomedcoop_capa.py.
"""
import torch

def build_bank(classes, attributes_by_class):
    return sorted({text for name in classes for text in attributes_by_class[name]})

def unit(v):
    return v / v.norm(dim=-1, keepdim=True)

def retrieve(fused_images, encoded_bank):
    # Both inputs have feature dimension 512. The implementation normalizes
    # the attribute features when building the bank and again in the retriever.
    x, bank = unit(fused_images), unit(unit(encoded_bank))
    scores, ids = torch.topk(x @ bank.T, 5, dim=1)
    return x, bank[ids], scores, ids

def aggregate(x, attributes, scores, query_proj, key_proj, value_proj):
    # Pass learned affine layers from the relevant checkpoint.
    q = query_proj(x).unsqueeze(1)
    k = key_proj(attributes)
    v = value_proj(attributes)
    logits = torch.bmm(q, k.transpose(1, 2)).squeeze(1) / 16 + scores
    weights = logits.softmax(-1)
    return unit(torch.bmm(weights.unsqueeze(1), v).squeeze(1)), weights

def scaffold(prefix, name):
    return prefix.replace('_', ' ') + ' x ' + name.replace('_', ' ') + '.'

def middle(word_vectors, shared_ctx, projected_mean):
    # word_vectors [C,256,768], shared_ctx [5,768], projected_mean [C,1,768].
    ctx = shared_ctx.unsqueeze(0).expand(len(word_vectors), -1, -1)
    return torch.cat([word_vectors[:, :1], ctx[:, :2], projected_mean,
                      ctx[:, 2:], word_vectors[:, 7:]], dim=1)

@torch.no_grad()
def teacher_filter(frozen_images, fixed_embeddings, logit_scale, tau):
    # fixed_embeddings [classes,50,512]. logit_scale is the positive multiplier.
    # The archived logic does not add an epsilon to the MAD or standard deviation.
    x = unit(frozen_images)
    values = []
    for j in range(fixed_embeddings.shape[1]):
        logits = logit_scale * x @ fixed_embeddings[:, j, :].T
        values.append(logits.max(dim=1).values.mean().item())
    s = torch.tensor(values)
    z = (s - s.median()) / (s - s.median()).abs().median()
    mask = ((z - z.mean()) / z.std()).abs() <= tau
    return unit(fixed_embeddings[:, mask].mean(dim=1)), mask
