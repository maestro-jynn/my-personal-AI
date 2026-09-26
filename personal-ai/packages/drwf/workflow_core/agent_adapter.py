"""
Agent adapter - cau noi duy nhat giua skill-prompt (agent_skills/*/SKILL.md)
va orchestrator-gate (workflow_core/orchestrator.py).

Luong du lieu:
    skill loader -> build prompt (skill content + context) -> LLM client
        -> raw dict (tho, CHUA validate) -> orchestrator safe_parse()

LLM client duoc chon theo bien moi truong DRWF_LLM_PROVIDER:
    "openai"   -> OpenAI Responses API (mac dinh)
    "anthropic"-> Anthropic Messages API
    "cli"      -> goi CLI qua subprocess (codex / claude / deepseek)

Neu khong co API key / CLI, nem AgentUnavailableError co mo ta ro rang -
orchestrator se escalate thanh "can nguoi kiem tra" thay vi crash.

Moi luot goi deu chay qua DecisionLogger voi model/model_version/tokens/cost
de giu nhat ky chi phi (guardrail "Record prompts, model versions, votes,
reasoning, costs").
"""

from __future__ import annotations

import json
import os
import pathlib
import shutil
import subprocess
import time
from typing import Any, Protocol

from workflow_core.orchestrator import AgentUnavailableError, DecisionLogger

# ---------------------------------------------------------------------------
# Skill loader
# ---------------------------------------------------------------------------

SKILLS_DIR = pathlib.Path(__file__).resolve().parent.parent / "agent_skills"
DEFAULT_SKILL_ROLE = {
    "clarify": "clarify-intent",
    "plan": "plan-conclusion",
    "consultant": "consultant-review",
    "worker": "implement-ticket",
    "checker": "check-delivery",
}


def load_skill(skill_name: str) -> str:
    """Doc noi dung SKILL.md cua mot skill. Nem AgentUnavailableError neu
    thieu thu muc / file, de orchestrator escalate co kiem soat."""
    path = SKILLS_DIR / skill_name / "SKILL.md"
    if not path.exists():
        raise AgentUnavailableError(
            f"Thieu skill '{skill_name}' tai {path} - khong the build prompt"
        )
    return path.read_text(encoding="utf-8")


def build_prompt(skill: str, context: dict[str, Any]) -> str:
    """Ghep skill + context thanh prompt day du cho LLM. Context la bat ky
    du lieu nao orchestrator muon truyen (spec, proposal, conclusion...)."""
    parts = [skill, "\n\n# Context\n", json.dumps(context, ensure_ascii=False, indent=2)]
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# LLM clients
# ---------------------------------------------------------------------------

class LLMClient(Protocol):
    def complete(self, prompt: str) -> str:
        """Tra ve text thong tu LLM cho prompt da cho."""


DEFAULT_TIMEOUT_S = int(os.getenv("DRWF_LLM_TIMEOUT", "120"))
DEFAULT_MAX_RETRIES = int(os.getenv("DRWF_LLM_RETRIES", "3"))


def _with_retry(fn, *, timeout: int = DEFAULT_TIMEOUT_S,
                max_retries: int = DEFAULT_MAX_RETRIES,
                context: str = "LLM call") -> str:
    """Goi fn() voi retry co backoff cho loi thoang qua (timeout / 5xx / 429).
    Neu het retry van loi -> nem AgentUnavailableError. Tranh treo pipeline
    khi LLM cham hoac API tam thoi loi."""
    for attempt in range(max_retries):
        try:
            return fn()
        except AgentUnavailableError:
            raise  # loi cau hinh / package -> khong retry
        except Exception as e:  # noqa: BLE001 - retry cho loi thoang qua
            if attempt == max_retries - 1:
                raise AgentUnavailableError(
                    f"{context} that bai sau {max_retries} lan: {e}"
                ) from e
            time.sleep(2 ** attempt)  # backoff: 1s, 2s, 4s...
    raise AssertionError("unreachable")


class _OpenAIClient:
    """OpenAI Responses API (mac dinh). Can env: OPENAI_API_KEY, tuy chon
    OPENAI_MODEL (mac dinh 'gpt-4o-mini')."""

    def __init__(self) -> None:
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        if not self.api_key:
            raise AgentUnavailableError(
                "DRWF_LLM_PROVIDER=openai nhung thieu OPENAI_API_KEY"
            )

    def complete(self, prompt: str) -> str:
        try:
            from openai import OpenAI
        except ImportError:
            raise AgentUnavailableError(
                "Chua cai 'openai' package: python -m pip install openai"
            ) from None

        def _call() -> str:
            client = OpenAI(api_key=self.api_key, timeout=DEFAULT_TIMEOUT_S)
            resp = client.responses.create(
                model=self.model,
                input=prompt,
                text={"format": {"type": "json_object"}},
            )
            return resp.output_text

        return _with_retry(_call, context=f"OpenAI {self.model}")


class _AnthropicClient:
    """Anthropic Messages API. Can env: ANTHROPIC_API_KEY, tuy chon
    ANTHROPIC_MODEL (mac dinh 'claude-sonnet-4-5')."""

    def __init__(self) -> None:
        self.api_key = os.getenv("ANTHROPIC_API_KEY")
        self.model = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-5")
        if not self.api_key:
            raise AgentUnavailableError(
                "DRWF_LLM_PROVIDER=anthropic nhung thieu ANTHROPIC_API_KEY"
            )

    def complete(self, prompt: str) -> str:
        try:
            import anthropic
        except ImportError:
            raise AgentUnavailableError(
                "Chua cai 'anthropic' package: python -m pip install anthropic"
            ) from None

        def _call() -> str:
            client = anthropic.Anthropic(
                api_key=self.api_key, timeout=DEFAULT_TIMEOUT_S
            )
            resp = client.messages.create(
                model=self.model,
                max_tokens=4096,
                messages=[{"role": "user", "content": prompt}],
            )
            return "".join(block.text for block in resp.content if block.type == "text")

        return _with_retry(_call, context=f"Anthropic {self.model}")


class _CliClient:
    """Goi CLI agent (codex / claude / deepseek) qua subprocess, yeu cau
    JSON output o stdout. Can env: DRWF_CLI_CMD (mac dinh 'codex').

    Vi du:
        set DRWF_CLI_CMD=codex exec --json
        set DRWF_CLI_CMD=claude -p --output-format json
    """

    def __init__(self) -> None:
        self.cmd = os.getenv("DRWF_CLI_CMD", "codex")
        exe = self.cmd.split()[0]
        if shutil.which(exe) is None:
            raise AgentUnavailableError(
                f"Khong tim thay CLI '{exe}' trong PATH (DRWF_CLI_CMD={self.cmd!r})"
            )

    def complete(self, prompt: str) -> str:
        proc = subprocess.run(
            self.cmd.split(),
            input=prompt,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=600,
        )
        if proc.returncode != 0:
            raise AgentUnavailableError(
                f"CLI {self.cmd!r} chay loi (exit {proc.returncode}): {proc.stderr[:500]}"
            )
        return proc.stdout


def make_client(provider: str | None = None) -> LLMClient:
    """Chon LLM client theo DRWF_LLM_PROVIDER. Mac dinh openai."""
    provider = (provider or os.getenv("DRWF_LLM_PROVIDER") or "openai").lower()
    if provider == "openai":
        return _OpenAIClient()
    if provider == "anthropic":
        return _AnthropicClient()
    if provider == "cli":
        return _CliClient()
    raise AgentUnavailableError(f"DRWF_LLM_PROVIDER khong hop le: {provider!r}")


# ---------------------------------------------------------------------------
# run_agent - cau noi chinh: skill -> prompt -> LLM -> raw dict
# ---------------------------------------------------------------------------

def _extract_json(text: str) -> dict[str, Any]:
    """Lay object JSON dau tien tu text. Xu ly truong hop LLM tra kem
    markdown fence hoac chu thich xung quanh."""
    text = text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        text = "\n".join(lines[1:-1]).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        if start != -1 and end > start:
            return json.loads(text[start : end + 1])
        raise


def run_agent(
    role: str,
    context: dict[str, Any],
    logger: DecisionLogger,
    client: LLMClient | None = None,
) -> dict[str, Any]:
    """Goi mot agent theo skill cua vai tro do, tra ve RAW DICT de
    orchestrator validate bang pydantic.

    role la mot trong: clarify | plan | consultant | worker | checker
    (map sang skill tuong ung trong agent_skills/).
    """
    skill_name = DEFAULT_SKILL_ROLE[role]
    skill = load_skill(skill_name)
    prompt = build_prompt(skill, context)

    client = client or make_client()
    raw_text = client.complete(prompt)
    logger.log(
        "agent_completed",
        role=role,
        skill=skill_name,
        model=getattr(client, "model", None),
    )

    try:
        return _extract_json(raw_text)
    except json.JSONDecodeError as e:
        logger.log("agent_json_parse_failed", role=role, raw=raw_text[:2000])
        raise AgentUnavailableError(
            f"Agent {role} tra ve text khong phai JSON hop le: {e}"
        ) from e


def make_header(spec: dict, logger: DecisionLogger,
                client: LLMClient | None = None) -> dict:
    return run_agent("plan", {"spec": spec}, logger, client)


def make_clarifier(spec: dict, logger: DecisionLogger,
                   client: LLMClient | None = None) -> dict:
    """Clarifier lam ro y dinh tu input tho. Tra ve raw dict dung
    ClarifierResult schema."""
    return run_agent("clarify", {"spec": spec}, logger, client)


def make_header_response(spec: dict, logger: DecisionLogger,
                         client: LLMClient | None = None) -> dict:
    """Header chon revise hoac defend sau khi Consultant chua approve.
    Tra ve raw dict dung HeaderResponse schema (action + proposal + response)."""
    return run_agent("plan", {"spec": spec, "phase": "respond"}, logger, client)


def make_consultant(proposal: dict, spec: dict, logger: DecisionLogger,
                    client: LLMClient | None = None) -> dict:
    return run_agent("consultant", {"proposal": proposal, "spec": spec},
                     logger, client)


def make_worker_preflight(task: dict, conclusion: dict,
                          logger: DecisionLogger,
                          client: LLMClient | None = None) -> dict:
    return run_agent("worker", {"task": task, "conclusion": conclusion},
                     logger, client)


def make_checker(artifact: dict, conclusion: dict,
                 logger: DecisionLogger,
                 client: LLMClient | None = None) -> dict:
    return run_agent("checker", {"artifact": artifact, "conclusion": conclusion},
                     logger, client)


def make_worker_implement(task: dict, conclusion: dict,
                          logger: DecisionLogger,
                          client: LLMClient | None = None) -> dict:
    """Worker thuc hien ticket sau khi preflight da duoc chap thuan. Tra ve
    raw dict co: {'artifacts': [...], 'test_evidence': {...}, 'notes': '...'}."""
    return run_agent(
        "worker",
        {"task": task, "conclusion": conclusion, "phase": "implement"},
        logger,
        client,
    )


def validate_implementation(raw: dict) -> None:
    """Kiem tra artifact worker tra ve sau khi implement co du cac field
    bat buoc khong (worker_id, artifact, test_evidence). Nem ValueError neu
    thieu, de orchestrator xu ly co kiem soat."""
    if not isinstance(raw, dict):
        raise ValueError("raw khong phai dict")
    required = ("worker_id", "artifact", "test_evidence")
    missing = [k for k in required if k not in raw]
    if missing:
        raise ValueError(f"thieu field bat buoc: {missing}")
    if not isinstance(raw["test_evidence"], dict):
        raise ValueError("test_evidence phai la dict")


# ---------------------------------------------------------------------------
# FakeClient - mo phong LLM cho demo va test, khong can API that
# ---------------------------------------------------------------------------

class FakeClient:
    """Tra ve raw dict dung schema cho tung agent, nhan dien role qua
    'name:' frontmatter trong SKILL.md (do load_skill ghep vao prompt).
    Dung cho demo va integration test - khong goi API that."""

    def __init__(self, checker_defects: list | None = None,
                 checker_tests: tuple = (10, 10, 0),
                 fail_provider: bool = False,
                 clarify_strategy: str = "proceed",
                 consultant_approved: bool = True,
                 header_action: str = "revise",
                 consultant_reject_rounds: int = 0):
        self.checker_defects = checker_defects or []
        self.checker_tests = checker_tests
        self.fail_provider = fail_provider
        self.clarify_strategy = clarify_strategy
        self.consultant_approved = consultant_approved
        self.header_action = header_action
        self.consultant_reject_rounds = consultant_reject_rounds
        self.consultant_round_count = 0
        self.calls: list[str] = []

    def complete(self, prompt: str) -> str:
        if self.fail_provider:
            raise AgentUnavailableError("FakeClient: thieu API key (mo phong)")
        skill = _skill_from_prompt(prompt)
        self.calls.append(skill)
        if skill == "implement-ticket" and '"phase": "implement"' in prompt:
            return _json({
                "worker_id": "worker-1",
                "module_id": "m1",
                "artifact": {"files": ["src/m1.py"]},
                "test_evidence": {
                    "total": self.checker_tests[0],
                    "passed": self.checker_tests[1],
                    "failed": self.checker_tests[2],
                },
            })
        if skill == "plan-conclusion" and '"phase": "respond"' in prompt:
            return _json(self._header_response())
        # Chi dem consultant khi that su goi consultant-review
        approved = (
            self._consultant_decision()
            if skill == "consultant-review"
            else self.consultant_approved
        )
        responses = {
            "clarify-intent": {
                "intent": "phat hien noi dung lap trong file",
                "requirements": [
                    {"id": "r1", "text": "Detect duplicate file content",
                     "source": "user_input"}
                ],
                "constraints": [],
                "non_goals": [],
                "unknowns": [] if self.clarify_strategy == "proceed" else ["chua ro yeu cau"],
                "strategy": self.clarify_strategy,
            },
            "plan-conclusion": {
                "chosen_approach": {"summary": "dung approach A", "rationale": "vi ly do B"},
                "non_goals": [],
                "rejected_alternatives": [],
                "acceptance_criteria": [{
                    "requirement_id": "r1",
                    "criterion": "X hoat dong",
                    "test_type": "automated",
                }],
                "module_boundaries": [{
                    "module_id": "m1", "name": "M1",
                    "responsibilities": ["lam X"],
                    "interfaces": [], "depends_on": [],
                }],
                "security_and_performance": [],
            },
            "consultant-review": {
                "approved": approved,
                "objections": [] if approved else ["can kiem tra lai"],
                "open_questions": [],
            },
            "implement-ticket": {
                "task_id": "m1", "module_id": "m1",
                "understanding": "hieu ro yeu cau module M1",
                "dependencies": [], "technical_decisions": [],
                "questions": [], "confidence": 0.9, "ready": True,
            },
            "check-delivery": {
                "reviewer_id": "checker-session-1",
                "defects": self.checker_defects,
                "test_evidence": {
                    "total": self.checker_tests[0],
                    "passed": self.checker_tests[1],
                    "failed": self.checker_tests[2],
                },
            },
        }
        return _json(responses[skill])

    def _consultant_decision(self) -> bool:
        """Mo phong Consultant: reject trong N vong dau (theo
        consultant_reject_rounds), sau do theo consultant_approved."""
        self.consultant_round_count += 1
        if self.consultant_round_count <= self.consultant_reject_rounds:
            return False
        return self.consultant_approved

    def _header_response(self) -> dict:
        """HeaderResponse: defend giu nguyen proposal, revise tra proposal moi."""
        proposal = {
            "chosen_approach": {"summary": "dung approach A", "rationale": "vi ly do B"},
            "non_goals": [],
            "rejected_alternatives": [],
            "acceptance_criteria": [{
                "requirement_id": "r1",
                "criterion": "X hoat dong",
                "test_type": "automated",
            }],
            "module_boundaries": [{
                "module_id": "m1", "name": "M1",
                "responsibilities": ["lam X"],
                "interfaces": [], "depends_on": [],
            }],
            "security_and_performance": [],
        }
        if self.header_action == "defend":
            return {
                "action": "defend",
                "proposal": proposal,
                "response": "giu nguyen vi da dam bao yeu cau",
            }
        return {
            "action": "revise",
            "proposal": proposal,
            "response": "da sua theo objection",
        }


def _skill_from_prompt(prompt: str) -> str:
    """Lay ten skill tu frontmatter 'name: ...' o dau SKILL.md."""
    for line in prompt.splitlines():
        if line.startswith("name: "):
            return line.split(":", 1)[1].strip()
    raise AssertionError(f"Khong tim thay skill trong prompt: {prompt[:300]}")


def _json(obj):
    return json.dumps(obj, ensure_ascii=False)
