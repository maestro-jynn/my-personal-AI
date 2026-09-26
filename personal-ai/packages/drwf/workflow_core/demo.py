"""
python -m workflow_core.demo

Demo cac gate chay duoc NGAY BAY GIO, khong can API that: (a) demo gate
compute_merge_decision() tren du lieu mau, (b) demo pipeline end-to-end
voi FakeClient (gia lap LLM tra ve raw dict dung schema). Muc dich: cho
thay toan bo pipeline chay duoc truoc khi cam API that vao agent_adapter.
"""
from workflow_core.agent_adapter import FakeClient
from workflow_core.models import AutomatedTestEvidence, CheckerResult, Defect
from workflow_core.orchestrator import DecisionLogger, compute_merge_decision, run_pipeline


def main() -> None:
    logger = DecisionLogger()
    print(f"run_id: {logger.run_id}")

    # Truong hop 1: checker tu xung passed nhung co blocking defect -> phai bi chan
    bad_result = CheckerResult(
        reviewer_id="checker-session-1",
        defects=[Defect(
            layer="implementation",
            detail="race condition o auth",
            severity="blocking",
        )],
        test_evidence=AutomatedTestEvidence(total=20, passed=20, failed=0),
    )
    decision = compute_merge_decision(bad_result, implementer_ids={"worker-1"}, logger=logger)
    print("Truong hop co blocking defect:", decision)
    assert decision["decision"] == "blocked"

    # Truong hop 2: sach, reviewer doc lap, test pass het -> merge
    good_result = CheckerResult(
        reviewer_id="checker-session-2",
        defects=[],
        test_evidence=AutomatedTestEvidence(total=20, passed=20, failed=0),
    )
    decision = compute_merge_decision(good_result, implementer_ids={"worker-1"}, logger=logger)
    print("Truong hop sach:", decision)
    assert decision["decision"] == "merge"

    # Truong hop 3: pipeline end-to-end voi FakeClient -> merge
    spec = {
        "goal": "Xay dung he thong phat hien noi dung lap trong file",
        "requirements": [
            {"id": "r1", "text": "Detect duplicate file content",
             "source": "user_input"}
        ],
        "constraints": [],
    }
    result = run_pipeline(spec, logger, client=FakeClient())
    print("\nPipeline end-to-end (FakeClient):", result["status"])
    assert result["status"] == "merge"

    print(f"\nLog day du tai: {logger.path}")


if __name__ == "__main__":
    main()
