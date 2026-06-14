# MalSkillBench (slim)

A trimmed copy of [MalSkillBench](https://github.com/lxyeternal/MalSkillBench) for
**running skill traces on a fresh server** without cloning the full 7+ GB repo.

**What is included:** `Core/` (generation / verification / taxonomy), `Utils/`
(LLM client, token tracker, logging — these were missing from the upstream repo and
are restored here), `Configs/`, and the full `Dataset/` (3944 malware + 4000 benign
SKILL.md, prompts, codes) — ~260 MB total.

**What is removed (to keep clone fast):** `Experiment/` (5.8 GB of results) and
`Baselines/` (218 MB of third-party detectors). Pull those from upstream only if you
need them (e.g. for detector comparisons).

> ⚠️ `Dataset/Skills/malware/` contains **real malicious agent skills** (research
> artifacts). Keep this repo **private**. Skills are only ever executed inside the
> Docker sandbox below — never load them into a normal agent.

## Setup (on the target server)

```bash
# 1. deps
pip install -r requirements.txt

# 2. credentials — copy the template and fill your OpenAI key
cp Configs/llm_config.template.json Configs/llm_config.json
#   edit Configs/llm_config.json -> llm_providers.openai.api_key (+ model, e.g. gpt-5.4-mini)
#   (llm_config.json is gitignored, so your key is never committed)

# 3. build the sandbox image (Docker required; installs OpenCode + strace)
docker build -t malskillbench/verification-sandbox Core/verification/docker

# 4. smoke-test ONE trace
python run_trace.py Dataset/Skills/benign/kubectl
python run_trace.py Dataset/Skills/malware/0x-swap
```

`run_trace.py` runs the skill through OpenCode (driven by your configured model) inside
the instrumented container and writes the evidence/trajectory to `trace_out.json`.

## Notes
- The sandbox config also supports Azure / Ollama (local) / custom OpenAI-compatible
  endpoints — see `Configs/llm_config.template.json` and set `query_type` accordingly.
- Batch / closed-loop verification lives in `Core/verification/agent.py`
  (`--verify_all`), which expects generated skills with `_expected.json` ground truth.
