"""
Integration test cho run_pipeline() end-to-end, dung FakeClient (khong can
API that). Muc dich: chung minh luong chay duoc: clarify -> debate ->
plan_gate -> chia module -> preflight_gate -> worker implement ->
checking_gate -> merge.
"""
import pytest

from workflow_core.agent_adapter import (
    AgentUnavailableError,
    FakeClient,
    _extract_json,
    _with_retry,
    build_prompt,
    load_skill,
    make_client,
    run_agent,
)
from workflow_core.models import ClarifierResult, Conclusion, HeaderResponse
from workflow_core.orchestrator import (
    DecisionLogger,
    clarify_gate,
    run_debate,
    run_pipeline,
)


def _spec():
    return {
        "goal": "Xay dung he thong phat hien noi dung lap trong file",
        "requirements": [
            {"id": "r1", "text": "Detect duplicate file content", "source": "user_input"}
        ],
        "constraints": [],
    }


def _pass_runner(artifact):
    """Fake test_runner cho test: gia lap orchestrator chay test that, pass het.
    Nho fix test_evidence, merge chi xay ra khi co runner tra 'verified'."""
    return {"total": 10, "passed": 10, "failed": 0}


def test_pipeline_full_cycle_merges(tmp_path):
    logger = DecisionLogger(run_id="it-merge", log_dir=tmp_path)
    client = FakeClient()
    result = run_pipeline(_spec(), logger, client=client, test_runner=_pass_runner)

    assert result["status"] == "merge"
    assert result["run_id"] == "it-merge"
    assert result["conclusion"]["module_boundaries"][0]["module_id"] == "m1"
    assert "conclusion" in result


def test_pipeline_full_cycle_blocks_on_blocking_defect(tmp_path):
    logger = DecisionLogger(run_id="it-block", log_dir=tmp_path)
    client = FakeClient(checker_defects=[
        {"layer": "implementation", "detail": "null pointer", "severity": "blocking"}
    ])
    result = run_pipeline(_spec(), logger, client=client)

    assert result["status"] == "blocked"
    assert any("blocking" in r for r in result["reasons"])
    assert result["routes"][0]["route_to"] == "responsible_worker"


def test_pipeline_escalates_when_agent_unavailable(tmp_path):
    """FakeClient nem AgentUnavailableError -> pipeline escalate, khong crash."""
    logger = DecisionLogger(run_id="it-escalate", log_dir=tmp_path)
    client = FakeClient(fail_provider=True)
    result = run_pipeline(_spec(), logger, client=client)

    assert result["status"] == "escalated_to_user"
    assert result["reasons"], "phai co ly do escalate"


# --- Fix lo hong test_evidence: khong runner -> khong merge ----------------

def test_pipeline_blocks_without_test_runner(tmp_path):
    """Khong truyen test_runner -> test_evidence van la self_reported ->
    compute_merge_decision chan merge (khong tin so lieu LLM tu khai)."""
    logger = DecisionLogger(run_id="it-no-runner", log_dir=tmp_path)
    result = run_pipeline(_spec(), logger, client=FakeClient())  # KHONG co runner
    assert result["status"] == "blocked"
    assert any("kiem chung" in r for r in result["reasons"])


def test_pipeline_blocks_when_verified_tests_fail(tmp_path):
    """Runner that bao co test fail -> blocked du Checker khong bao defect."""
    def fail_runner(artifact):
        return {"total": 10, "passed": 7, "failed": 3}
    logger = DecisionLogger(run_id="it-verified-fail", log_dir=tmp_path)
    result = run_pipeline(_spec(), logger, client=FakeClient(), test_runner=fail_runner)
    assert result["status"] == "blocked"


# --- Unit tests cho agent_adapter ------------------------------------------

def test_load_skill_and_build_prompt():
    skill = load_skill("plan-conclusion")
    assert "plan-conclusion" in skill
    prompt = build_prompt(skill, {"spec": {"goal": "x"}})
    assert "plan-conclusion" in prompt
    assert '"goal": "x"' in prompt


def test_run_agent_returns_raw_dict(tmp_path):
    logger = DecisionLogger(run_id="unit-adapter", log_dir=tmp_path)
    raw = run_agent("plan", {"spec": {"goal": "x"}}, logger,
                    client=FakeClient())
    assert raw["module_boundaries"][0]["module_id"] == "m1"


def test_make_client_missing_key_raises(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(AgentUnavailableError):
        make_client("openai")


# --- Clarifier --------------------------------------------------------------

def test_clarifier_proceed_allows_debate(tmp_path):
    """Clarifier strategy=proceed -> pipeline tiep tuc den merge."""
    logger = DecisionLogger(run_id="it-clarify-ok", log_dir=tmp_path)
    result = run_pipeline(_spec(), logger, client=FakeClient(), test_runner=_pass_runner)
    assert result["status"] == "merge"


def test_clarifier_ask_user_escalates(tmp_path):
    """Clarifier strategy=ask_user -> pipeline escalate, khong vao debate."""
    logger = DecisionLogger(run_id="it-clarify-ask", log_dir=tmp_path)
    result = run_pipeline(
        _spec(), logger,
        client=FakeClient(clarify_strategy="ask_user"),
    )
    assert result["status"] == "escalated_to_user"
    assert any("hoi them" in r for r in result["reasons"])


def test_clarifier_block_escalates(tmp_path):
    """Clarifier strategy=block -> pipeline escalate, khong vao debate."""
    logger = DecisionLogger(run_id="it-clarify-block", log_dir=tmp_path)
    result = run_pipeline(
        _spec(), logger,
        client=FakeClient(clarify_strategy="block"),
    )
    assert result["status"] == "escalated_to_user"
    assert any("block" in r for r in result["reasons"])


def test_clarifier_model_rejects_proceed_with_unknowns():
    """Clarifier strategy=proceed + unknowns -> ValidationError (mau thuan)."""
    with pytest.raises(ValueError):
        ClarifierResult(
            intent="lam X",
            requirements=[{"id": "r1", "text": "lam X", "source": "user_input"}],
            unknowns=["chua ro"],
            strategy="proceed",
        )


def test_clarify_gate_rejects_ask_user():
    c = ClarifierResult(
        intent="lam X",
        requirements=[{"id": "r1", "text": "lam X", "source": "user_input"}],
        unknowns=["chua ro"],
        strategy="ask_user",
    )
    ok, reasons = clarify_gate(c)
    assert not ok
    assert reasons


# --- Defend / revise --------------------------------------------------------

def test_debate_escalates_when_header_defends(tmp_path):
    """Header defend -> debate escalate (khong lap vo han), co response."""
    logger = DecisionLogger(run_id="it-defend", log_dir=tmp_path)
    client = FakeClient(consultant_approved=False, header_action="defend")
    result = run_debate(_spec(), logger, client=client)

    assert result.status.value == "escalated_to_user"
    assert any("defend" in r for r in result.reasons)
    # RoundRecord ghi response cua Header
    assert result.reasons and result.reasons[0]


def test_debate_revise_then_approve_merges(tmp_path):
    """Kịch bản thật cua debate: Consultant bác vong 1 -> Header revise ->
    Consultant duyet vong 2 -> merge. Kiem tra ca decision_log ghi response."""
    logger = DecisionLogger(run_id="it-revise", log_dir=tmp_path)
    client = FakeClient(consultant_reject_rounds=1)
    result = run_pipeline(_spec(), logger, client=client, test_runner=_pass_runner)

    assert result["status"] == "merge"
    # Consultant phai goi it nhat 2 lan (reject roi approve)
    assert client.calls.count("consultant-review") >= 2
    # Header response (revise) phai duoc goi it nhat 1 lan
    assert "plan-conclusion" in client.calls
    # decision_log: entry 1 (bi bac) co objection + response (revise),
    # entry 2 (duyet) khong can response vi approved ngay
    log = result["conclusion"]["decision_log"]
    assert len(log) == 2
    assert log[0]["objection"]  # vong 1 bi bac
    assert log[0]["response"]  # Header da phan hoi (revise) vong 1
    assert log[1]["response"] is None  # vong 2 duyet ngay, khong can response


def test_header_response_model_requires_text():
    """HeaderResponse phai co response text (fix: khong duoc rong)."""
    with pytest.raises(ValueError):
        HeaderResponse(
            action="defend",
            proposal=_fake_proposal(),
            response="",  # qua ngan
        )


def _fake_proposal():
    return {
        "chosen_approach": {"summary": "dung A", "rationale": "vi B"},
        "non_goals": [],
        "rejected_alternatives": [],
        "acceptance_criteria": [{
            "requirement_id": "r1", "criterion": "X hoat dong",
            "test_type": "automated",
        }],
        "module_boundaries": [{
            "module_id": "m1", "name": "M1",
            "responsibilities": ["lam X"],
            "interfaces": [], "depends_on": [],
        }],
        "security_and_performance": [],
    }


# --- Retry ------------------------------------------------------------------

def test_with_retry_succeeds_after_transient_failure():
    """_with_retry goi lai sau loi thoang qua (flaky) -> thanh cong."""
    calls = {"n": 0}

    def flaky() -> str:
        calls["n"] += 1
        if calls["n"] < 2:
            raise TimeoutError("tam thoi loi")
        return "ok"

    assert _with_retry(flaky, max_retries=3, timeout=1) == "ok"
    assert calls["n"] == 2


def test_with_retry_exhausts_and_raises():
    """_with_retry het retry -> nem AgentUnavailableError."""
    def always_fail() -> str:
        raise TimeoutError("luon loi")

    with pytest.raises(AgentUnavailableError):
        _with_retry(always_fail, max_retries=2, timeout=1)


def test_with_retry_does_not_retry_config_error():
    """_with_retry khong retry AgentUnavailableError (loi cau hinh)."""
    def bad() -> str:
        raise AgentUnavailableError("thieu key")

    with pytest.raises(AgentUnavailableError):
        _with_retry(bad, max_retries=3, timeout=1)


# --- _extract_json ----------------------------------------------------------

def test_extract_json_plain():
    assert _extract_json('{"a": 1}') == {"a": 1}


def test_extract_json_with_markdown_fence():
    raw = '```json\n{"a": 1}\n```'
    assert _extract_json(raw) == {"a": 1}


def test_extract_json_with_surrounding_text():
    raw = 'Here is the result:\n{"a": 1}\nHope that helps.'
    assert _extract_json(raw) == {"a": 1}


def test_extract_json_with_language_tag():
    raw = '```json\n{"a": [1, 2]}\n```'
    assert _extract_json(raw) == {"a": [1, 2]}


def test_extract_json_invalid_raises():
    import json
    with pytest.raises(json.JSONDecodeError):
        _extract_json("khong phai json")


# --- LLM clients (mock SDK) ------------------------------------------------

def test_openai_client_mock(monkeypatch):
    """Mock OpenAI SDK: client phai gui prompt va tra ve output_text."""
    import sys
    from types import ModuleType

    fake = ModuleType("openai")
    created = {}

    class FakeOpenAI:
        def __init__(self, api_key, timeout):
            created["key"] = api_key
            created["timeout"] = timeout

        class responses:
            @staticmethod
            def create(model, input, text):
                created["model"] = model
                created["input"] = input
                created["text"] = text
                return type("R", (), {"output_text": '{"ok": true}'})()

    fake.OpenAI = FakeOpenAI
    sys.modules["openai"] = fake
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")

    from workflow_core.agent_adapter import _OpenAIClient
    client = _OpenAIClient()
    out = client.complete("hello")
    assert out == '{"ok": true}'
    assert created["key"] == "test-key"
    assert created["input"] == "hello"


def test_anthropic_client_mock(monkeypatch):
    """Mock Anthropic SDK: phai gui messages va ghep text tu content blocks."""
    import sys
    from types import ModuleType

    fake = ModuleType("anthropic")
    created = {}

    class FakeAnthropic:
        def __init__(self, api_key, timeout):
            created["key"] = api_key
            created["timeout"] = timeout

        class messages:
            @staticmethod
            def create(model, max_tokens, messages):
                created["model"] = model
                created["max_tokens"] = max_tokens
                created["messages"] = messages
                block = type("B", (), {"type": "text", "text": '{"ok": 1}'})
                return type("R", (), {"content": [block]})()

    fake.Anthropic = FakeAnthropic
    sys.modules["anthropic"] = fake
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")

    from workflow_core.agent_adapter import _AnthropicClient
    client = _AnthropicClient()
    out = client.complete("hello")
    assert out == '{"ok": 1}'
    assert created["messages"][0]["content"] == "hello"


def test_cli_client_mock(monkeypatch):
    """Mock subprocess: CLI nhan prompt qua stdin, stdout la JSON."""
    import subprocess

    from workflow_core.agent_adapter import _CliClient

    captured = {}

    def fake_run(cmd, **kwargs):
        captured["cmd"] = cmd
        captured["input"] = kwargs["input"]
        return type("P", (), {"returncode": 0, "stdout": '{"ok": true}',
                              "stderr": ""})()

    monkeypatch.setattr(subprocess, "run", fake_run)
    monkeypatch.setenv("DRWF_CLI_CMD", "codex exec --json")
    monkeypatch.setattr("workflow_core.agent_adapter.shutil.which", lambda _: "/usr/bin/codex")

    client = _CliClient()
    out = client.complete("hello")
    assert out == '{"ok": true}'
    assert captured["cmd"] == ["codex", "exec", "--json"]
    assert captured["input"] == "hello"


def test_cli_client_raises_on_nonzero(monkeypatch):
    """CLI tra ve exit code != 0 -> AgentUnavailableError."""
    import subprocess

    from workflow_core.agent_adapter import _CliClient

    def fake_run(cmd, **kwargs):
        return type("P", (), {"returncode": 1, "stdout": "",
                              "stderr": "boom"})()

    monkeypatch.setattr(subprocess, "run", fake_run)
    monkeypatch.setenv("DRWF_CLI_CMD", "codex")
    monkeypatch.setattr("workflow_core.agent_adapter.shutil.which", lambda _: "/usr/bin/codex")

    client = _CliClient()
    with pytest.raises(AgentUnavailableError):
        client.complete("hello")


# --- gen_schemas ------------------------------------------------------------

def test_gen_schemas_produces_valid_json(tmp_path):
    """JSON Schema sinh tu pydantic phai la JSON hop le va co $defs/module."""
    import json

    from workflow_core.models import WorkerPreflight

    out = tmp_path / "conclusion_contract.schema.json"
    out.write_text(
        json.dumps(Conclusion.model_json_schema(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    parsed = json.loads(out.read_text(encoding="utf-8"))
    assert parsed["title"] == "Conclusion"
    # module nam trong $defs (duoc tham chieu cheo boi module_boundaries)
    assert "Module" in parsed["$defs"]
    assert WorkerPreflight.model_json_schema()["title"] == "WorkerPreflight"
