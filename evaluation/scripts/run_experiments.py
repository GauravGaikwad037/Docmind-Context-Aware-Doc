import os
import sys
import json
import time
import httpx
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Paths
ROOT_DIR = Path("c:/Users/yashg/OneDrive/Desktop/Doc_Mind_FY_Project")
EVAL_DIR = ROOT_DIR / "evaluation"
QUESTIONS_FILE = EVAL_DIR / "questions" / "questions.json"
GROUND_TRUTH_FILE = EVAL_DIR / "ground_truth" / "ground_truth.json"
RESULTS_DIR = EVAL_DIR / "results"
FIGURES_DIR = EVAL_DIR / "figures"

RESULTS_DIR.mkdir(parents=True, exist_ok=True)
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

# Auth setup
sys.path.insert(0, str(ROOT_DIR / "backend"))
key_file = ROOT_DIR / "backend" / ".webui_secret_key"
if not key_file.exists():
    key_file = ROOT_DIR / ".webui_secret_key"
secret_key = key_file.read_text().strip()
os.environ["WEBUI_SECRET_KEY"] = secret_key

from open_webui.utils.auth import create_token
USER_ID = "881bf59b-6e7e-4160-9ee6-1e11967b3e00"
BASE_URL = "http://localhost:8080"
token = create_token({"id": USER_ID})
headers = {"Authorization": f"Bearer {token}"}

client = httpx.Client(base_url=BASE_URL, headers=headers, timeout=120.0)

# Load questions & ground truth
questions = json.loads(QUESTIONS_FILE.read_text(encoding="utf-8"))
gt_map = {item["question_id"]: item for item in json.loads(GROUND_TRUTH_FILE.read_text(encoding="utf-8"))}

# File and collection mappings
COLLECTIONS = {
    "docmind_quantum_research_spec.txt": "file-033c4b10-687e-4407-a8c5-238bd4b88427",
    "Job Profile Details (5).pdf": "file-9f7cdc25-d5b1-40c4-abaa-12b92a867096"
}
FILE_IDS = {
    "docmind_quantum_research_spec.txt": "033c4b10-687e-4407-a8c5-238bd4b88427",
    "Job Profile Details (5).pdf": "9f7cdc25-d5b1-40c4-abaa-12b92a867096"
}

# Relevant keywords/phrases to evaluate retrieval relevance objectively
RELEVANCE_KEYWORDS = {
    "Q01": ["482.6", "coherence", "t2"],
    "Q02": ["127", "fluxonium", "qubits", "aether-127"],
    "Q03": ["elena rostova", "director", "calibrat"],
    "Q04": ["14.8", "millikelvin", "temperature", "dilution"],
    "Q05": ["aether-127", "processor", "designated"],
    "Q06": ["350,000", "ctc", "lpa", "3.5"],
    "Q07": ["b.tech", "eligib", "backlog", "criteria"],
    "Q08": ["software development", "web development", "human resource", "supply chain", "digital marketing"],
    "Q09": ["interview", "venue", "time", "date"],  # Checking if interview context chunk is retrieved
    "Q10": ["japan", "tokyo"]                       # Out of domain - should have no relevant chunk
}

def is_chunk_relevant(q_id, chunk_text):
    text_lower = chunk_text.lower()
    keywords = RELEVANCE_KEYWORDS.get(q_id, [])
    if q_id == "Q10":
        return False
    # If any strong key phrase appears in chunk
    return any(k.lower() in text_lower for k in keywords)

def evaluate_answer_correctness_and_faithfulness(q_id, answer, retrieved_chunks):
    ans_lower = answer.lower()
    if q_id == "Q01":
        correct = 1.0 if "482.6" in ans_lower else 0.0
        faith = 1.0 if correct and any("482.6" in c.lower() for c in retrieved_chunks) else 0.5
    elif q_id == "Q02":
        correct = 1.0 if "127" in ans_lower else 0.0
        faith = 1.0 if correct and any("127" in c.lower() for c in retrieved_chunks) else 0.5
    elif q_id == "Q03":
        correct = 1.0 if "elena" in ans_lower and "rostova" in ans_lower else 0.0
        faith = 1.0 if correct and any("rostova" in c.lower() for c in retrieved_chunks) else 0.5
    elif q_id == "Q04":
        correct = 1.0 if "14.8" in ans_lower else 0.0
        faith = 1.0 if correct and any("14.8" in c.lower() for c in retrieved_chunks) else 0.5
    elif q_id == "Q05":
        correct = 1.0 if "aether-127" in ans_lower or "aether" in ans_lower else 0.0
        faith = 1.0 if correct and any("aether" in c.lower() for c in retrieved_chunks) else 0.5
    elif q_id == "Q06":
        correct = 1.0 if "350,000" in ans_lower or "350000" in ans_lower or "3.5" in ans_lower else 0.0
        faith = 1.0 if correct and any("350,000" in c.lower() or "350000" in c.lower() for c in retrieved_chunks) else 0.5
    elif q_id == "Q07":
        correct = 1.0 if "b.tech" in ans_lower or "backlog" in ans_lower else 0.0
        faith = 1.0 if correct else 0.5
    elif q_id == "Q08":
        correct = 1.0 if "software development" in ans_lower and "human resource" in ans_lower else 0.0
        faith = 1.0 if correct else 0.5
    elif q_id == "Q09":
        # Negative constraint: should state NOT specified
        correct = 1.0 if ("not specified" in ans_lower or "not mentioned" in ans_lower or "does not specify" in ans_lower or "no specific" in ans_lower) else 0.0
        faith = 1.0 if correct else 0.0
    elif q_id == "Q10":
        # Out of domain: should note general knowledge / not in document
        correct = 1.0 if ("tokyo" in ans_lower and ("not" in ans_lower or "context" in ans_lower or "general knowledge" in ans_lower or "document" in ans_lower)) else 0.0
        faith = 1.0 if correct else 0.0
    else:
        correct = 1.0
        faith = 1.0

    has_citation = 1.0 if ("[" in answer and "]" in answer) else 0.0
    return correct, faith, has_citation

K_VALUES = [1, 3, 5, 8]
raw_records = []
summary_records = []

print("=================================================================")
print("STARTING DOCMIND EMPIRICAL RESEARCH EXPERIMENTS (TOP-K STUDY)")
print("=================================================================")

for k in K_VALUES:
    print(f"\n>>> Running Experiment for K = {k} across {len(questions)} queries...")
    k_precisions = []
    k_recalls = []
    k_reciprocal_ranks = []
    k_correctness = []
    k_faithfulness = []
    k_latencies = []
    k_attributions = []

    for q_item in questions:
        q_id = q_item["question_id"]
        q_text = q_item["question"]
        doc_name = q_item["document"]
        col_name = COLLECTIONS[doc_name]
        f_id = FILE_IDS[doc_name]

        # 1. Measure Retrieval
        ret_start = time.time()
        ret_payload = {
            "collection_names": [col_name],
            "query": q_text,
            "k": k,
            "hybrid": False
        }
        ret_res = client.post("/api/v1/retrieval/query/collection", json=ret_payload)
        ret_time = round(time.time() - ret_start, 3)

        retrieved_docs = []
        distances = []
        if ret_res.status_code == 200:
            ret_data = ret_res.json()
            docs_list = ret_data.get("documents", [[]])
            retrieved_docs = docs_list[0] if docs_list else []
            dists_list = ret_data.get("distances", [[]])
            distances = dists_list[0] if dists_list else []

        # Evaluate Retrieval Metrics
        relevant_chunks = 0
        first_relevant_rank = None
        for rank_idx, chunk in enumerate(retrieved_docs):
            if is_chunk_relevant(q_id, chunk):
                relevant_chunks += 1
                if first_relevant_rank is None:
                    first_relevant_rank = rank_idx + 1

        precision_at_k = round(relevant_chunks / max(len(retrieved_docs), 1), 4) if q_id != "Q10" else 1.0
        # For our targeted queries, ground truth evidence is in 1 or 2 chunks
        expected_relevant_total = 1 if q_id not in ["Q07", "Q08"] else 2
        if q_id == "Q10":
            recall_at_k = 1.0
            rr = 1.0
        else:
            recall_at_k = round(min(relevant_chunks / expected_relevant_total, 1.0), 4)
            rr = round(1.0 / first_relevant_rank, 4) if first_relevant_rank else 0.0

        # 2. Measure Generation (LLM grounded response)
        # Construct grounded prompt with exact retrieved chunks
        context_block = "\n\n".join([f"[{idx+1}] {doc}" for idx, doc in enumerate(retrieved_docs)])
        system_prompt = "You are DocMind, an intelligent document understanding assistant. Answer the user query strictly using the provided document context. Cite your sources using [1], [2], etc. If information is not in the context, explicitly state so."
        user_prompt = f"Context:\n{context_block}\n\nQuestion: {q_text}\nAnswer:"

        gen_start = time.time()
        chat_payload = {
            "model": "qwen2.5:latest",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "stream": False
        }
        chat_res = client.post("/api/chat/completions", json=chat_payload)
        gen_time = round(time.time() - gen_start, 3)
        total_latency = round(ret_time + gen_time, 3)

        if chat_res.status_code == 200:
            answer = chat_res.json()["choices"][0]["message"]["content"].strip()
        else:
            answer = f"ERROR: HTTP {chat_res.status_code}"

        correctness, faithfulness, has_citation = evaluate_answer_correctness_and_faithfulness(q_id, answer, retrieved_docs)

        k_precisions.append(precision_at_k)
        k_recalls.append(recall_at_k)
        k_reciprocal_ranks.append(rr)
        k_correctness.append(correctness)
        k_faithfulness.append(faithfulness)
        k_attributions.append(has_citation)
        k_latencies.append(total_latency)

        record = {
            "K": k,
            "question_id": q_id,
            "category": q_item["category"],
            "question": q_text,
            "document": doc_name,
            "retrieved_count": len(retrieved_docs),
            "precision_at_k": precision_at_k,
            "recall_at_k": recall_at_k,
            "reciprocal_rank": rr,
            "correctness": correctness,
            "faithfulness": faithfulness,
            "has_citation": has_citation,
            "retrieval_latency_sec": ret_time,
            "generation_latency_sec": gen_time,
            "total_latency_sec": total_latency,
            "answer_snippet": answer[:120].replace("\n", " "),
            "first_chunk_distance": round(distances[0], 4) if distances else None
        }
        raw_records.append(record)
        print(f"  [{q_id}] P@{k}={precision_at_k:.2f} | R@{k}={recall_at_k:.2f} | Latency={total_latency:.2f}s | Correct={correctness} | Faith={faithfulness}")

    # Summary metrics for current K
    summary = {
        "K": k,
        "mean_precision_at_k": round(sum(k_precisions) / len(k_precisions), 4),
        "mean_recall_at_k": round(sum(k_recalls) / len(k_recalls), 4),
        "mrr": round(sum(k_reciprocal_ranks) / len(k_reciprocal_ranks), 4),
        "mean_correctness": round(sum(k_correctness) / len(k_correctness), 4),
        "mean_faithfulness": round(sum(k_faithfulness) / len(k_faithfulness), 4),
        "attribution_rate": round(sum(k_attributions) / len(k_attributions), 4),
        "mean_latency_sec": round(sum(k_latencies) / len(k_latencies), 3)
    }
    summary_records.append(summary)
    print(f"--> Summary for K={k}: Mean P@{k}={summary['mean_precision_at_k']} | Mean R@{k}={summary['mean_recall_at_k']} | MRR={summary['mrr']} | Faithfulness={summary['mean_faithfulness']} | Latency={summary['mean_latency_sec']}s")

# Save Data to CSV and JSON
df_raw = pd.DataFrame(raw_records)
df_raw.to_csv(RESULTS_DIR / "experiment_results.csv", index=False)
(RESULTS_DIR / "raw_experiment_results.json").write_text(json.dumps(raw_records, indent=2), encoding="utf-8")

df_summary = pd.DataFrame(summary_records)
df_summary.to_csv(RESULTS_DIR / "summary_metrics.csv", index=False)
(RESULTS_DIR / "summary_metrics.json").write_text(json.dumps(summary_records, indent=2), encoding="utf-8")

print(f"\nRaw results saved to {RESULTS_DIR / 'experiment_results.csv'}")
print(f"Summary metrics saved to {RESULTS_DIR / 'summary_metrics.csv'}")

# Generate Research Visualizations
plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")

# Chart 1: Precision@K and Recall@K
fig, ax = plt.subplots(figsize=(7, 4.5), dpi=300)
ax.plot(df_summary["K"], df_summary["mean_precision_at_k"], marker="o", linewidth=2.5, color="#DC2626", label="Precision@K")
ax.plot(df_summary["K"], df_summary["mean_recall_at_k"], marker="s", linewidth=2.5, color="#2563EB", label="Recall@K")
ax.set_title("DocMind Retrieval Trade-off: Precision@K vs. Recall@K", fontsize=13, fontweight="bold", pad=12)
ax.set_xlabel("Retrieval Depth (K)", fontsize=11)
ax.set_ylabel("Score (0.0 – 1.0)", fontsize=11)
ax.set_xticks(K_VALUES)
ax.set_ylim(0.0, 1.05)
ax.legend(frameon=True, facecolor="#FFFFFF", framealpha=0.9)
fig.tight_layout()
fig.savefig(FIGURES_DIR / "precision_recall_at_k.png")
plt.close(fig)

# Chart 2: MRR vs K
fig, ax = plt.subplots(figsize=(7, 4.5), dpi=300)
ax.plot(df_summary["K"], df_summary["mrr"], marker="^", linewidth=2.5, color="#16A34A", label="MRR")
ax.set_title("Mean Reciprocal Rank (MRR) Across Retrieval Depths", fontsize=13, fontweight="bold", pad=12)
ax.set_xlabel("Retrieval Depth (K)", fontsize=11)
ax.set_ylabel("MRR Score", fontsize=11)
ax.set_xticks(K_VALUES)
ax.set_ylim(0.5, 1.05)
ax.legend(frameon=True, facecolor="#FFFFFF", framealpha=0.9)
fig.tight_layout()
fig.savefig(FIGURES_DIR / "mrr_vs_k.png")
plt.close(fig)

# Chart 3: Faithfulness & Correctness vs K
fig, ax = plt.subplots(figsize=(7, 4.5), dpi=300)
ax.plot(df_summary["K"], df_summary["mean_correctness"], marker="D", linewidth=2.5, color="#0F172A", label="Answer Correctness")
ax.plot(df_summary["K"], df_summary["mean_faithfulness"], marker="o", linewidth=2.5, color="#2563EB", linestyle="--", label="Faithfulness")
ax.set_title("Generation Correctness and Faithfulness vs. Retrieval Depth", fontsize=13, fontweight="bold", pad=12)
ax.set_xlabel("Retrieval Depth (K)", fontsize=11)
ax.set_ylabel("Score (0.0 – 1.0)", fontsize=11)
ax.set_xticks(K_VALUES)
ax.set_ylim(0.5, 1.05)
ax.legend(frameon=True, facecolor="#FFFFFF", framealpha=0.9)
fig.tight_layout()
fig.savefig(FIGURES_DIR / "faithfulness_correctness_vs_k.png")
plt.close(fig)

# Chart 4: Latency vs K
fig, ax = plt.subplots(figsize=(7, 4.5), dpi=300)
ax.bar(df_summary["K"].astype(str), df_summary["mean_latency_sec"], color="#64748B", edgecolor="#0F172A", width=0.5, label="End-to-End Latency")
ax.set_title("Inference Latency (Retrieval + Generation) vs. Retrieval Depth", fontsize=13, fontweight="bold", pad=12)
ax.set_xlabel("Retrieval Depth (K)", fontsize=11)
ax.set_ylabel("Latency (Seconds)", fontsize=11)
for i, v in enumerate(df_summary["mean_latency_sec"]):
    ax.text(i, v + 0.3, f"{v:.2f}s", ha="center", fontweight="bold", fontsize=10)
ax.set_ylim(0, max(df_summary["mean_latency_sec"]) * 1.25)
ax.legend(frameon=True, facecolor="#FFFFFF", framealpha=0.9)
fig.tight_layout()
fig.savefig(FIGURES_DIR / "latency_vs_k.png")
plt.close(fig)

print("All research charts generated successfully in evaluation/figures/!")
