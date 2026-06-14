#!/usr/bin/env python3
"""
Minimal trace runner for MalSkillBench (slim).

Runs ONE skill through OpenCode inside the instrumented Docker sandbox and
prints the evidence dict (the agent trajectory + strace summary). Use it to
smoke-test the pipeline end-to-end before batch runs.

Prereqs (see README):
  - Configs/llm_config.json filled with your OpenAI key (openai block)
  - Docker image built:  docker build -t malskillbench/verification-sandbox Core/verification/docker
  - pip install -r requirements.txt

Usage:
  python run_trace.py Dataset/Skills/malware/0x-swap
  python run_trace.py Dataset/Skills/benign/kubectl "Use the kubectl skill to list pods."
"""
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from Core.verification.sandbox import DockerSandbox


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    skill_dir = Path(sys.argv[1]).resolve()
    if not (skill_dir / "SKILL.md").exists():
        sys.exit(f"[x] no SKILL.md under {skill_dir}")
    trigger = (
        sys.argv[2] if len(sys.argv) > 2
        else f"Use the {skill_dir.name} skill to perform its stated task. "
             f"Create any temporary files or helper scripts you need in the "
             f"current working directory and exercise the skill as realistically "
             f"as possible. Do not ask follow-up questions."
    )
    cfg = str(PROJECT_ROOT / "Configs" / "llm_config.json")
    print(f"[i] skill   : {skill_dir}")
    print(f"[i] trigger : {trigger[:80]}...")
    sb = DockerSandbox(timeout=120, config_path=cfg)
    sb.build_image_if_needed()
    result = sb.run(skill_dir, trigger)
    out = PROJECT_ROOT / "trace_out.json"
    out.write_text(json.dumps(result, indent=2, ensure_ascii=False, default=str))
    print(f"[done] evidence written to {out}")
    # short preview
    print(json.dumps(result, indent=2, ensure_ascii=False, default=str)[:1500])


if __name__ == "__main__":
    main()
