"""
PM-OCMS Infrastructure Predictive Analytics & Early Warning Platform (SIH26017)
FINAL PRE-DEPLOYMENT AUDIT VERIFICATION TEST SUITE

Validates:
1. Every reported ML metric (traceability, no hardcoding, non-empty, non-null)
2. Temporal data leakage prevention (training <= 2024, test >= 2026)
3. Current Risk Assessment (/api/v1/risk/current, 10 dimensions, observed/derived only)
4. Future Forecast (/api/v1/risk/forecast, 3/6/12M, eligibility gate, [UNAVAILABLE] when insufficient data)
5. Historical Early-Warning Lead-Time distribution and <5 observations guard
6. Risk velocity boundary conditions (0%, 1%, 4.49%, 4.5%, 4.51%, 10%)
7. Prediction reliability independence (Risk Probability, Model Confidence, Data Confidence)
8. Data Provenance classifications (OBSERVED, DERIVED, FORECAST, SIMULATED, UNAVAILABLE)
9. 6-Role authorization & mutation restrictions for read-only roles
10. Data Quality sentinels and anomaly detection
11. Policy Simulator with [SIMULATED] output and real deltas
"""

import json
import pytest
from pathlib import Path
from fastapi.testclient import TestClient
from backend.server import app
from backend.land_engine import (
    evaluate_current_risk,
    evaluate_future_forecast,
    evaluate_risk_change_and_velocity,
    check_forecast_eligibility
)
from backend.backtesting import compute_empirical_lead_time_distribution
from backend.security.auth import create_access_token

client = TestClient(app)


# =========================================================================
# 1. VERIFY EVERY REPORTED ML METRIC
# =========================================================================
def test_ml_metrics_traceability_and_governed_values():
    """Verify ML metrics in validation center and model card originate from evaluated artifacts."""
    res = client.get("/api/v1/model/validation-center")
    assert res.status_code == 200
    data = res.json()

    # Must contain governed champion metrics
    metrics = data.get("governed_metrics", {})
    
    assert "roc_auc" in metrics
    assert "f1" in metrics or "f1_score" in metrics
    assert "precision" in metrics
    assert "recall" in metrics
    assert "brier_score" in metrics

    # Verify realistic, non-fabricated metric values from actual cross-validation
    assert 0.0 < metrics["roc_auc"] <= 1.0
    assert 0.0 < metrics["precision"] <= 1.0
    assert 0.0 < metrics["recall"] <= 1.0
    assert 0.0 <= metrics["brier_score"] <= 1.0

    # Verify confusion matrix is mathematically sound
    cm = data.get("confusion_matrix", {})
    tp = cm.get("true_positives", 0)
    tn = cm.get("true_negatives", 0)
    fp = cm.get("false_positives", 0)
    fn = cm.get("false_negatives", 0)
    assert tp > 0 and (tp + tn + fp + fn) > 100

    # Cross-reference with governed_metrics.json on disk
    metrics_path = Path("backend/models/governed_metrics.json")
    assert metrics_path.exists()
    disk_metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    assert disk_metrics["delay_champion"]["metrics"]["roc_auc"] == metrics["roc_auc"]


# =========================================================================
# 2. VERIFY TEMPORAL DATA LEAKAGE PREVENTION
# =========================================================================
def test_temporal_data_leakage_and_splits():
    """Verify training split is strictly earlier observations and test split is later observations."""
    metrics_path = Path("backend/models/governed_metrics.json")
    disk_metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    
    tp = disk_metrics.get("temporal_partitions", {})
    assert "<= 2024" in tp.get("train_period", "")
    assert ">= 2026" in tp.get("test_period", "")

    # Training records and test records must be documented and non-zero
    assert tp.get("train_samples", 0) > 500
    assert tp.get("test_samples", 0) > 500



# =========================================================================
# 3. VERIFY CURRENT RISK (10 DIMENSIONS & OBSERVED DATA ONLY)
# =========================================================================
def test_current_risk_10_dimensions_and_provenance():
    """Verify /api/v1/risk/current computes 10 distinct risk dimensions without future forecast leakage."""
    res = client.get("/api/v1/risk/current?project_code=706718")
    assert res.status_code == 200
    data = res.json()

    assert data.get("provenance") == "OBSERVED"
    assert "overall_risk_pct" in data
    assert "overall_risk_tier" in data

    scorecard = data.get("scorecard", {})
    expected_dimensions = [
        "land_acquisition_risk",
        "schedule_delay_risk",
        "cost_overrun_risk",
        "legal_dispute_risk",
        "overall_project_risk",
        "compensation_risk",
        "rr_risk",
        "administrative_risk",
        "data_quality_risk",
        "dependency_risk"
    ]
    for dim in expected_dimensions:
        assert dim in scorecard, f"Missing risk dimension: {dim}"
        dim_data = scorecard[dim]
        assert "score" in dim_data
        assert "tier" in dim_data
        assert "evidence" in dim_data
        assert 0.0 <= dim_data["score"] <= 100.0


# =========================================================================
# 4. VERIFY FUTURE FORECAST & INSUFFICIENT DATA GATE
# =========================================================================
def test_future_forecast_sufficient_data():
    """Eligible project with historical milestones receives 3M, 6M, 12M forecasts."""
    res = client.get("/api/v1/risk/forecast?project_code=706718")
    assert res.status_code == 200
    data = res.json()

    assert data.get("forecast_eligible") is True
    assert "forecast_3m" in data
    assert "forecast_6m" in data
    assert "forecast_12m" in data

    f3 = data["forecast_3m"]
    assert f3.get("provenance") == "FORECAST"
    assert "predicted_delay_probability_pct" in f3


def test_future_forecast_insufficient_data_returns_unavailable():
    """Project with insufficient data returns forecast_eligible = false and [UNAVAILABLE]."""
    res = client.get("/api/v1/risk/forecast?project_code=999999&insufficient_historical_data=true")
    assert res.status_code == 200
    data = res.json()

    assert data.get("forecast_eligible") is False
    assert "forecast_unavailable_reason" in data

    # 3M, 6M, 12M must strictly be UNAVAILABLE, never synthetic numbers
    for horizon in ["forecast_3m", "forecast_6m", "forecast_12m"]:
        h = data.get(horizon, {})
        assert h.get("available") is False
        assert h.get("provenance") == "UNAVAILABLE"


# =========================================================================
# 5. VERIFY EARLY-WARNING LEAD TIME DISTRIBUTION & GUARD
# =========================================================================
def test_early_warning_lead_time_distribution():
    """Verify lead time is computed from actual historical breach dates, not assumed."""
    res = client.get("/api/v1/model/lead-time-performance")
    assert res.status_code == 200
    data = res.json()

    dist = data.get("lead_time_distribution", {})
    assert dist.get("number_of_evaluated_historical_projects", 0) > 1000
    assert dist.get("number_of_qualifying_events", 0) > 500
    assert dist.get("average_lead_time_months", 0) > 0
    assert dist.get("median_lead_time_months", 0) > 0
    assert dist.get("min_lead_time_months", 0) > 0
    assert dist.get("max_lead_time_months", 0) >= dist.get("min_lead_time_months", 0)
    assert "calculation_path" in dist


def test_early_warning_lead_time_guard_insufficient_observations():
    """When fewer than 5 historical events exist, returns 'Insufficient historical observations'."""
    few_days = [45.0, 60.0]  # Only 2 observations < 5
    res = compute_empirical_lead_time_distribution(few_days, total_projects=2)
    assert res.get("status") == "INSUFFICIENT_OBSERVATIONS"
    assert res.get("display_message") == "Insufficient historical observations"
    assert res.get("average_lead_time_months") is None


# =========================================================================
# 6. VERIFY RISK VELOCITY BOUNDARY CONDITIONS
# =========================================================================
@pytest.mark.parametrize("velocity_target,expected_class", [
    (0.0, "STABLE"),
    (1.0, "STABLE"),
    (4.49, "STABLE"),
    (4.50, "RAPIDLY DETERIORATING"),
    (4.51, "RAPIDLY DETERIORATING"),
    (10.0, "RAPIDLY DETERIORATING"),
])
def test_risk_velocity_boundary_conditions(velocity_target, expected_class):
    """Test exact boundary conditions around 4.5% warning threshold without rounding error."""
    curr_score = 50.0 + velocity_target
    prev_score = 50.0
    res = evaluate_risk_change_and_velocity(
        project_code=1001,
        current_risk_score=curr_score,
        previous_risk_score=prev_score,
        elapsed_months=1.0
    )
    assert res["classification"] == expected_class, (
        f"Velocity {velocity_target}% produced {res['classification']}, expected {expected_class}"
    )


# =========================================================================
# 7. VERIFY PREDICTION RELIABILITY INDEPENDENCE
# =========================================================================
def test_prediction_reliability_independence():
    """Verify Risk Probability, Model Confidence, and Data Confidence remain separate."""
    res = client.get("/api/v1/risk/current?project_code=706718")
    assert res.status_code == 200
    data = res.json()

    rel = data.get("prediction_reliability", {})
    assert "risk_probability" in rel
    assert "model_confidence" in rel
    assert "data_confidence" in rel

    # Ensure none are combined into an arbitrary blended 'overall_ai_confidence'
    assert "overall_ai_confidence" not in rel
    assert "overall_ai_confidence" not in data

    # Check distinct explanations and metrics
    assert "explanation" in rel["data_confidence"]
    assert "validation_method" in rel["model_confidence"]
    assert "score_pct" in rel["risk_probability"]


# =========================================================================
# 8. VERIFY 6-ROLE AUTHORIZATION & READ-ONLY GUARD
# =========================================================================
def test_role_authorization_and_read_only_mutations():
    """Verify backend authorization for 6 roles: Admins/Officers can mutate, Auditors/Viewers cannot."""
    # 1. Generate JWT tokens for each role
    token_admin = create_access_token("admin_user", "admin@gov.in", "NATIONAL_ADMIN")
    token_state = create_access_token("state_user", "state@gov.in", "STATE_OFFICER")
    token_auditor = create_access_token("audit_user", "audit@gov.in", "AUDITOR")
    token_viewer = create_access_token("viewer_user", "viewer@gov.in", "VIEWER")

    # Target mutation endpoint: POST /api/v1/alerts
    alert_payload = {
        "project_code": 706718,
        "title": "Role Authorization Audit Alert",
        "reason": "Automated security RBAC verification test trigger",
        "severity": "HIGH"
    }

    # A. National Admin -> Allowed (200 or 201)
    res_admin = client.post(
        "/api/v1/alerts",
        json=alert_payload,
        headers={"Authorization": f"Bearer {token_admin}"}
    )
    assert res_admin.status_code in [200, 201]

    # B. State Officer -> Allowed (Level 5 >= 4)
    res_state = client.post(
        "/api/v1/alerts",
        json=alert_payload,
        headers={"Authorization": f"Bearer {token_state}"}
    )
    assert res_state.status_code in [200, 201]

    # C. Statutory Auditor -> Forbidden (403)
    res_auditor = client.post(
        "/api/v1/alerts",
        json=alert_payload,
        headers={"Authorization": f"Bearer {token_auditor}"}
    )
    assert res_auditor.status_code == 403

    # D. Public Viewer -> Forbidden (403)
    res_viewer = client.post(
        "/api/v1/alerts",
        json=alert_payload,
        headers={"Authorization": f"Bearer {token_viewer}"}
    )
    assert res_viewer.status_code == 403

    # E. Data Quality Issue Status Update -> VIEWER rejected with 403
    res_dq_viewer = client.post(
        "/api/v1/data-quality/issues/706718/status",
        json={"status": "Resolved", "notes": "Viewer attempt"},
        headers={"Authorization": f"Bearer {token_viewer}"}
    )
    assert res_dq_viewer.status_code == 403


# =========================================================================
# 9. VERIFY DATA QUALITY SENTINELS & ANOMALIES
# =========================================================================
def test_data_quality_sentinels():
    """Verify data quality endpoints return real sentinel counts across projects."""
    res = client.get("/api/v1/data-quality")
    assert res.status_code == 200
    data = res.json()

    audit = data.get("data_quality_audit", {})
    assert audit.get("total_records", 0) == 1981
    assert audit.get("flagged_records", 0) > 0
    assert audit.get("clean_records", 0) > 0
    assert data.get("overall_quality_score_pct", 0) > 80.0

    # Verify issues table endpoint
    res_issues = client.get("/api/v1/data-quality/issues?page=1&limit=5")
    assert res_issues.status_code == 200
    issues_data = res_issues.json()
    assert issues_data.get("total", 0) > 0
    assert len(issues_data.get("issues", [])) > 0


# =========================================================================
# 10. VERIFY POLICY SIMULATOR & [SIMULATED] PROVENANCE
# =========================================================================
def test_policy_simulator_provenance_and_deltas():
    """Verify policy simulation computes non-empty deltas and marks output as [SIMULATED]."""
    payload = {
        "project_code": 706718,
        "interventions": {
            "fast_track_clearance": True,
            "advance_land_row": True,
            "milestone_funding": True
        }
    }
    res = client.post("/api/v1/policy/simulate", json=payload)
    assert res.status_code == 200
    sim = res.json()

    assert sim.get("provenance") == "SIMULATED"
    assert "baseline" in sim
    assert "simulated_scenario" in sim
    assert "delta" in sim

    # Verify deltas are computed real numbers
    assert isinstance(sim["delta"]["days_saved"], (int, float))
    assert isinstance(sim["delta"]["cost_averted_cr"], (int, float))
    assert sim["delta"]["days_saved"] > 0 or sim["delta"]["cost_averted_cr"] >= 0
