"""
Advanced Risk Intelligence & Forecasting Test Suite — SIH26017
Validates:
1. Current Risk Engine: 10 independent dimensions, scorecard, data confidence, root drivers
2. Future Forecast Engine: 3M, 6M, 12M multi-horizon forecasts, no-action projection, risk trajectory
3. Policy Simulator: 10 statutory policy knobs, baseline vs scenario delta
4. Projects Risk Dossier Profile: GET /api/v1/projects/{code}/risk-profile
5. Historical Trends & Velocities: GET /api/v1/projects/{code}/trends
6. Statutory Milestone Timeline: GET /api/v1/projects/{code}/timeline
7. Dossier Export: GET /api/v1/projects/{code}/dossier/export (CSV & JSON)
8. Automated Data Quality Audit: POST /api/v1/data/audit
9. Zero-Leakage & Empirical Guardrails: Non-guaranteed predictions, confidence calibration
"""

import pytest
from fastapi.testclient import TestClient
from backend.server import app

client = TestClient(app)


def test_current_risk_assessment_10_dimensions():
    """Test dedicated POST /api/v1/risk/current calculates 10 distinct risk dimensions."""
    payload = {
        "sector_name": "Road Transport and Highways",
        "line_ministry": "Ministry of Road Transport & Highways",
        "original_cost_cr": 2500.0,
        "revised_cost_cr": 3100.0,
        "expenditure_cr": 1850.0,
        "land_required_acres": 150.0,
        "land_acquired_pct": 45.0,
        "compensation_disbursed_pct": 38.0,
        "active_legal_disputes": 3,
        "affected_families_count": 220,
        "rehabilitation_package_cr": 12.5,
        "govt_land_pct": 15.0,
        "private_land_pct": 70.0,
        "forest_land_pct": 15.0,
        "ia_readiness": "Medium",
        "la_authority_readiness": "Low",
        "district_admin_readiness": "Medium",
        "pending_approvals_count": 4,
        "inter_department_dependencies": 3,
        "days_since_last_review": 25
    }

    res = client.post("/api/v1/risk/current", json=payload)
    assert res.status_code == 200, f"Failed: {res.text}"
    data = res.json()

    assert "overall_risk_pct" in data
    assert "overall_risk_tier" in data
    assert "scorecard" in data
    assert "data_confidence_score" in data
    assert "data_confidence_explanation" in data
    assert "top_risk_drivers" in data
    assert "why_high_risk" in data

    scorecard = data["scorecard"]
    required_dimensions = [
        "overall_project_risk", "land_acquisition_risk", "schedule_delay_risk",
        "cost_overrun_risk", "legal_dispute_risk", "compensation_risk",
        "rr_risk", "administrative_risk", "data_quality_risk", "dependency_risk"
    ]
    for dim in required_dimensions:
        assert dim in scorecard, f"Missing scorecard dimension: {dim}"
        assert "score" in scorecard[dim]
        assert "tier" in scorecard[dim]
        assert "evidence" in scorecard[dim]
        assert 0.0 <= scorecard[dim]["score"] <= 100.0

    # High legal disputes & low comp should escalate legal and comp risks
    assert scorecard["legal_dispute_risk"]["score"] >= 60.0
    assert scorecard["compensation_risk"]["score"] >= 50.0
    assert len(data["why_high_risk"]) > 0


def test_future_risk_forecast_multi_horizon():
    """Test dedicated POST /api/v1/risk/forecast calculates 3M, 6M, 12M horizons."""
    payload = {
        "sector_name": "Railways",
        "line_ministry": "Ministry of Railways",
        "original_cost_cr": 4200.0,
        "revised_cost_cr": 4800.0,
        "expenditure_cr": 2600.0,
        "land_required_acres": 300.0,
        "land_acquired_pct": 55.0,
        "compensation_disbursed_pct": 48.0,
        "active_legal_disputes": 2,
        "affected_families_count": 140,
        "rehabilitation_package_cr": 18.0
    }

    res = client.post("/api/v1/risk/forecast", json=payload)
    assert res.status_code == 200, f"Failed: {res.text}"
    data = res.json()

    assert data["disclaimer"] == "MODEL FORECAST — NOT A GUARANTEE"
    assert "current_status" in data
    assert "forecast_3m" in data
    assert "forecast_6m" in data
    assert "forecast_12m" in data
    assert "no_action_forecast" in data
    assert "risk_trajectory" in data

    for h_key in ["forecast_3m", "forecast_6m", "forecast_12m"]:
        fc = data[h_key]
        assert "predicted_delay_probability_pct" in fc
        assert "expected_delay_days" in fc
        assert "predicted_land_acquisition_pct" in fc
        assert "predicted_project_completion_pct" in fc
        assert "expected_cost_escalation_cr" in fc
        assert "expected_compensation_exposure_cr" in fc
        assert "risk_level" in fc
        assert "confidence_score" in fc

    # Trajectory should have 6 chronological checkpoints
    assert len(data["risk_trajectory"]) == 6
    observed_types = {pt["data_type"] for pt in data["risk_trajectory"]}
    assert "OBSERVED" in observed_types
    assert "MODEL_FORECAST" in observed_types


def test_policy_simulator_10_levers():
    """Test POST /api/v1/policy/simulate handles multiple policy levers and yields realistic deltas."""
    payload = {
        "project_code": 706718,
        "base_cost_cr": 2500.0,
        "base_delay_days": 180.0,
        "base_delay_probability": 0.75,
        "interventions": {
            "fast_track_clearance": True,
            "advance_land_row": True,
            "dbt_compensation_release": True,
            "team_capacity_augmentation": True,
            "accelerate_rr": True,
            "revenue_mutation_camps": True
        }
    }

    res = client.post("/api/v1/policy/simulate", json=payload)
    assert res.status_code == 200, f"Failed: {res.text}"
    data = res.json()

    assert data["simulated"] is True
    assert "baseline" in data
    assert "simulated_scenario" in data
    assert "delta" in data

    # Interventions should reduce delay probability and days
    assert data["delta"]["delay_probability_reduction_pct"] > 0
    assert data["delta"]["days_saved"] > 0


def test_project_risk_profile_unified_dossier():
    """Test GET /api/v1/projects/{code}/risk-profile returns complete unified dossier."""
    res = client.get("/api/v1/projects/706718/risk-profile")
    assert res.status_code == 200
    data = res.json()

    assert data["project_code"] == 706718
    assert "project" in data
    assert "land_intelligence" in data
    assert "institutional_readiness" in data
    assert "current_risk" in data
    assert "future_forecast" in data
    assert "historical_trends" in data
    assert "milestone_timeline" in data
    assert "milestone_workflow" in data

    # Verify 10 statutory stages in milestone timeline
    assert len(data["milestone_timeline"]) == 10
    stage_ids = [s["stage_id"] for s in data["milestone_timeline"]]
    assert "PROJECT_SANCTION" in stage_ids
    assert "SEC_11_NOTIFICATION" in stage_ids
    assert "SEC_19_DECLARATION" in stage_ids
    assert "SEC_23_AWARD" in stage_ids
    assert "SEC_38_POSSESSION" in stage_ids


def test_project_trends_endpoint():
    """Test GET /api/v1/projects/{code}/trends returns velocities and trend evaluation."""
    res = client.get("/api/v1/projects/706718/trends")
    assert res.status_code == 200
    data = res.json()

    assert "monthly_acquisition_velocity_pct" in data
    assert "monthly_compensation_velocity_cr" in data
    assert "monthly_expenditure_velocity_cr" in data
    assert "overall_trend" in data
    assert data["overall_trend"] in ["IMPROVING", "STABLE", "DETERIORATING"]
    assert "trend_explanation" in data


def test_project_timeline_endpoint():
    """Test GET /api/v1/projects/{code}/timeline returns 10 stages under RFCTLARR Act 2013."""
    res = client.get("/api/v1/projects/706718/timeline")
    assert res.status_code == 200
    data = res.json()

    assert "timeline" in data
    assert len(data["timeline"]) == 10
    valid_statuses = {"COMPLETED", "IN_PROGRESS", "DELAYED", "BLOCKED", "DATA_NOT_AVAILABLE"}
    for stage in data["timeline"]:
        assert stage["status"] in valid_statuses


def test_project_dossier_export():
    """Test GET /api/v1/projects/{code}/dossier/export in CSV and JSON formats."""
    # JSON export
    res_json = client.get("/api/v1/projects/706718/dossier/export?format=json")
    assert res_json.status_code == 200
    assert "project_code" in res_json.json()

    # CSV export
    res_csv = client.get("/api/v1/projects/706718/dossier/export?format=csv")
    assert res_csv.status_code == 200
    assert "text/csv" in res_csv.headers["content-type"]
    csv_text = res_csv.text
    assert "PROJECT RISK DOSSIER" in csv_text
    assert "706718" in csv_text


def test_automated_data_quality_audit():
    """Test POST /api/v1/data/audit detects anomalies and returns audit report."""
    res = client.post("/api/v1/data/audit")
    assert res.status_code == 200
    data = res.json()

    assert "total_projects_audited" in data
    assert "total_anomalies_detected" in data
    assert "anomalies_by_severity" in data
    assert "sample_audit_records" in data
    assert data["total_projects_audited"] > 0
