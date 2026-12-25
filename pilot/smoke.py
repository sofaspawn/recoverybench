"""Two real conversations to check the full-module path without provider access."""
from llama_cpp import Llama
from experiment import trial, replay
from suite import ROOT


def main():
    model = "qwen2.5-coder-0.5b-instruct-q4_k_m"
    llm = Llama(model_path=str(ROOT/"build"/(model+".gguf")), n_ctx=4096,
                n_threads=4, n_threads_batch=4, verbose=False)

    def local(endpoint, name, messages):
        return llm.create_chat_completion(messages=messages, max_tokens=512,
                                          temperature=0.6, seed=731)

    for task in ("python-feed-partial", "python-feed-misled"):
        dest = ROOT/"build"/"smoke"/task
        trial(dest, task, model, 0, "local", local)
        result = replay(dest)
        print(task, result["passed"], result["failed"][:4], flush=True)
    llm.close()


if __name__ == "__main__":
    main()
