import os
from llama_cpp import Llama
from huggingface_hub import hf_hub_download

MODEL_REPO = os.getenv("MODEL_REPO", "bartowski/Meta-Llama-3-8B-Instruct-GGUF")
MODEL_FILE = os.getenv("MODEL_FILE", "Meta-Llama-3-8B-Instruct-Q4_K_M.gguf")
MODEL_DIR = os.getenv("MODEL_DIR", "models")
HF_TOKEN = os.getenv("HF_TOKEN")

LLM_N_CTX = int(os.getenv("LLM_N_CTX", "4096"))
LLM_N_GPU_LAYERS = int(os.getenv("LLM_N_GPU_LAYERS", "0"))
LLM_N_THREADS = int(os.getenv("LLM_N_THREADS", str(max(1, (os.cpu_count() or 2) - 1))))

os.makedirs(MODEL_DIR, exist_ok=True)

MODEL_PATH = os.path.join(MODEL_DIR, MODEL_FILE)

# Télécharger le modèle si non présent
if not os.path.exists(MODEL_PATH):
    print("Téléchargement du modèle...")
    download_kwargs = dict(
        repo_id=MODEL_REPO,
        filename=MODEL_FILE,
        local_dir=MODEL_DIR
    )
    if HF_TOKEN:
        download_kwargs["token"] = HF_TOKEN

    downloaded_path = hf_hub_download(**download_kwargs)
    MODEL_PATH = downloaded_path

print("Chargement du modèle Llama...")
llm = Llama(
    model_path=MODEL_PATH,
    n_ctx=LLM_N_CTX,
    n_gpu_layers=LLM_N_GPU_LAYERS,
    n_threads=LLM_N_THREADS,
    verbose=False
)
print("Modèle chargé.")

def chat(system: str, user: str, temperature=0.2, max_tokens=800):
    response = llm.create_chat_completion(
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user}
        ],
        temperature=temperature,
        max_tokens=max_tokens,
    )
    return response["choices"][0]["message"]["content"]
