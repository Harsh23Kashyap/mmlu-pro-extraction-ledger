"""Mapping from released prediction files to Table 2 rows of arXiv 2406.01574v6, fixed before any evaluation-cohort scoring."""

EVAL_DIR = "../../cache/repos/MMLU-Pro/eval_results"
N_QUESTIONS = 12032

# file, Table 2 name, Table 2 overall CoT accuracy, group (base = pretrained only; tuned = instruction or chat tuned)
TABLE2 = [
    ("model_outputs_gpt4o(2024-05-13)_5shots.zip", "GPT-4o", 72.6, "tuned"),
    ("model_outputs_Meta-Llama-3-8B-Instruct_5shots.zip", "Llama-3-8B-Instruct", 41.0, "tuned"),
    ("model_outputs_Meta-Llama-3-8B_5shots.zip", "Llama-3-8B", 35.4, "base"),
    ("model_outputs_Meta-Llama-3-70B-Instruct_5shots.zip", "Llama-3-70B-Instruct", 56.2, "tuned"),
    ("model_outputs_Phi-3-mini-4k-instruct_5shots.zip", "Phi-3-mini-4k-instruct", 45.7, "tuned"),
    ("model_outputs_Mixtral-8x7B-Instruct-v0.1_5shots.zip", "Mixtral-8x7B-Instruct-v0.1", 43.3, "tuned"),
    ("model_outputs_Qwen1.5-72B-Chat_5shots.zip", "Qwen1.5-72B-Chat", 52.6, "tuned"),
    ("model_outputs_c4ai-command-r-v01_5shots.zip", "c4ai-command-r-v01", 37.9, "tuned"),
    ("model_outputs_Meta-Llama-3-70B_5shots.zip", "Llama-3-70B", 52.8, "base"),
    ("model_outputs_Qwen1.5-110B_5shots.zip", "Qwen1.5-110B", 49.9, "base"),
    ("model_outputs_Yi-34B_5shots.zip", "Yi-34B", 43.0, "base"),
    ("model_outputs_Mixtral-8x7B-v0.1_5shots.zip", "Mixtral-8x7B-v0.1", 41.0, "base"),
    ("model_outputs_Llama-2-70b-hf_5shots.zip", "Llama-2-70B", 37.5, "base"),
    ("model_outputs_gemma-7b_5shots.zip", "Gemma-7B", 33.7, "base"),
    ("model_outputs_Mistral-7B-v0.1_5shots.zip", "Mistral-7B-v0.1", 30.9, "base"),
]

# Released open-weight files scored by the same local harness but not listed in Table 2 (no reported value).
EXTRA = [
    ("model_outputs_Meta-Llama-3_1-70B_5shots.zip", "Llama-3.1-70B", None, "base"),
    ("model_outputs_Meta-Llama-3_1-8B_5shots.zip", "Llama-3.1-8B", None, "base"),
    ("model_outputs_Llama-2-7b-hf_5shots.zip", "Llama-2-7B", None, "base"),
    ("model_outputs_Llama-2-13b-hf_5shots.zip", "Llama-2-13B", None, "base"),
    ("model_outputs_Mistral-7B-v0.2-hf_5shots.zip", "Mistral-7B-v0.2", None, "base"),
    ("model_outputs_Yi-6B_5shots.zip", "Yi-6B", None, "base"),
    ("model_outputs_Meta-Llama-3_1-70B-Instruct_5shots.zip", "Llama-3.1-70B-Instruct", None, "tuned"),
    ("model_outputs_Meta-Llama-3_1-8B-Instruct_5shots.zip", "Llama-3.1-8B-Instruct", None, "tuned"),
    ("model_outputs_Mistral-7B-Instruct-v0.1_5shots.zip", "Mistral-7B-Instruct-v0.1", None, "tuned"),
    ("model_outputs_Mistral-7B-Instruct-v0.2_5shots.zip", "Mistral-7B-Instruct-v0.2", None, "tuned"),
    ("model_outputs_Qwen1.5-7B-Chat_5shots.zip", "Qwen1.5-7B-Chat", None, "tuned"),
    ("model_outputs_Qwen1.5-14B-Chat_5shots.zip", "Qwen1.5-14B-Chat", None, "tuned"),
    ("model_outputs_Yi-6b-Chat_5shots.zip", "Yi-6B-Chat", None, "tuned"),
]

ALL = TABLE2 + EXTRA
DEV_SLICE = ["GPT-4o", "Llama-3-8B-Instruct", "Llama-3-8B"]
EVAL_COHORT = [name for _, name, _, _ in ALL if name not in DEV_SLICE]


def entry(name):
    for row in ALL:
        if row[1] == name:
            return row
    raise KeyError(name)
