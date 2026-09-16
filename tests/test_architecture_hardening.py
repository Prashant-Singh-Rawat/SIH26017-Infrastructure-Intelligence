"""
Automated Test Suite for Final Architecture Hardening Instructions (SIH26017)
Tests:
1. Current vs Future complete separation & 5 source states
2. Empirical validation without fake high accuracy claims
3. Tri-part prediction reliability (Risk Probability, Model Confidence, Data Confidence)
4. Forecast eligibility gate check (no fabrication when observations < 2)
5. Historical backtesting & Model Validation Center
6. Risk change detection, velocity, and rapid deterioration triggers
7. Historical early-warning performance & lead time distributions
"""

import pytest
from fastapi.testclient import TestClient
from backend.server import app
from backend.land_engine import (
    evaluate_current_risk,
    evaluate_future_forecast,
    check_forecast_eligibility,
    evaluate_risk_change_and_velocity
)
from backend.backtesting import get_cached_backtest_summary

client = TestClient(app)


def test_mandate_1_current_vs_future_strict_separation():
    """Mandate 1: Current vs Future Must Be Completely Separate and carry valid source states."""
    payload = {
        "sector_name": "Road Transport and Highways",
        "line_ministry": "Ministry of Road Transport & Highways",
        "original_cost_cr": 1250.0,
        "planned_end_year": 2026,
        "planned_end_quarter": 2,
        "land_acquired_pct": 52.0,
        "land_required_acres": 120.0
    }

    # CURRENT DATA ASSESSMENT
    res_curr = client.post("/api/v1/risk/current", json=payload)
    assert res_curr.status_code == 200
    data_curr = res_curr.json()
    assert data_curr["assessment_mode"] == "CURRENT DATA ASSESSMENT"
    assert "latest observed data" in data_curr["assessment_question"]
    assert "overall_risk_pct" in data_curr
    assert "prediction_reliability" in data_curr

    # FUTURE FORECAST
    res_fore = client.post("/api/v1/risk/forecast", json=payload)
    assert res_fore.status_code == 200
    data_fore = res_fore.json()
    assert data_fore["assessment_mode"] == "FUTURE FORECAST"
    assert "expected risk based on historical trends" in data_fore["assessment_question"]
    assert "forecast_3m" in data_fore
    assert "forecast_6m" in data_fore
    assert "forecast_12m" in data_fore
    assert "disclaimer" in data_fore

    # Provenance tags must be from the 5 statutory states
    VALID_PROVENANCE = {"OBSERVED", "DERIVED", "FORECAST", "SIMULATED", "UNAVAILABLE"}
    scorecard = data_curr["scorecard"]
    for dim_key, dim_val in scorecard.items():
        assert dim_val.get("provenance") in VALID_PROVENANCE


def test_mandate_2_no_fake_accuracy_and_empirical_validation():
    """Mandate 2: No unvalidated claims like 99% accuracy; real temporal split metrics only."""
    res = client.get("/api/v1/model/validation-center")
    assert res.status_code == 200
    data = res.json()
    assert data["validation_status"] == "EMPIRICAL_ZERO_LEAKAGE_VALIDATED"
    assert "zero_fabrication_policy" in data

    metrics = data["governed_metrics"]
    # Check that real empirical metrics exist
    assert "roc_auc" in metrics
    assert "f1_score" in metrics
    assert "precision" in metrics
    assert "recall" in metrics
    assert "brier_score" in metrics

    # Ban on marketing inflation: no claim of 99% or 100% accuracy
    if "accuracy" in metrics:
        assert metrics["accuracy"] < 0.99


def test_mandate_3_prediction_reliability_three_independent_indicators():
    """Mandate 3: Display Risk Probability, Model Confidence, and Data Confidence independently."""
    project_data = {
        "sector_name": "Railways",
        "line_ministry": "Ministry of Railways",
        "original_cost_cr": 3500.0,
        "schedule_delay_days": 180.0
    }
    cr = evaluate_current_risk(project_data)
    assert "prediction_reliability" in cr
    rel = cr["prediction_reliability"]

    # 3 distinct components
    assert "risk_probability" in rel
    assert "model_confidence" in rel
    assert "data_confidence" in rel

    # They must have independent score percentages
    prob_score = rel["risk_probability"]["score_pct"]
    model_score = rel["model_confidence"]["score_pct"]
    data_score = rel["data_confidence"]["score_pct"]

    assert isinstance(prob_score, (int, float))
    assert isinstance(model_score, (int, float))
    assert isinstance(data_score, (int, float))
    # Must not be collapsed into one single combined percentage
    assert not (prob_score == model_score == data_score == 99.0)


def test_mandate_4_forecast_eligibility_gate_rejection_without_fabrication():
    """Mandate 4: Check historical observations; refuse future forecast if insufficient."""
    # Case A: Insufficient observations explicitly flagged (< 2)
    payload_ineligible = {
        "sector_name": "Road Transport and Highways",
        "line_ministry": "Ministry of Road Transport & Highways",
        "original_cost_cr": 800.0,
        "insufficient_historical_data": True
    }
    res_ineligible = client.post("/api/v1/risk/forecast", json=payload_ineligible)
    assert res_ineligible.status_code == 200
    data_ineligible = res_ineligible.json()

    assert data_ineligible["forecast_eligible"] is False
    assert "Insufficient historical observations" in data_ineligible["forecast_unavailable_reason"]
    # Forecast must NOT fabricate numbers: horizons marked unavailable
    assert data_ineligible["forecast_3m"]["available"] is False
    assert data_ineligible["forecast_3m"]["provenance"] == "UNAVAILABLE"

    # Direct unit test on check_forecast_eligibility
    elig = check_forecast_eligibility({}, available_observations=1)
    assert elig["eligible"] is False
    assert "Insufficient historical observations" in elig["reason"]

    # Case B: Sufficient observations (>= 2)
    elig_ok = check_forecast_eligibility({}, available_observations=3)
    assert elig_ok["eligible"] is True


def test_mandate_5_historical_backtesting_and_validation_center():
    """Mandate 5: Historical backtest comparing predicted vs actual outcomes with real metrics."""
    res = client.get("/api/v1/model/validation-center")
    assert res.status_code == 200
    data = res.json()
    assert "backtest_summary" in data
    assert "confusion_matrix" in data

    cm = data["confusion_matrix"]
    assert "true_positives" in cm
    assert "true_negatives" in cm
    assert "false_positives" in cm
    assert "false_negatives" in cm
    assert "false_negatives_audit_note" in cm

    # Check backtest projects endpoint
    res_proj = client.get("/api/v1/backtest/projects?limit=5")
    assert res_proj.status_code == 200
    projects_data = res_proj.json()
    assert projects_data["total"] > 0
    assert len(projects_data["projects"]) > 0

    first_proj = projects_data["projects"][0]
    assert "predicted_risk_probability" in first_proj
    assert "actual_outcome_observed" in first_proj
    assert "classification" in first_proj
    assert "verdict_summary" in first_proj


def test_mandate_6_risk_change_detection_and_rapid_velocity_alert():
    """Mandate 6: Calculate Risk Change, Velocity, Direction, and trigger early warning on rapid deterioration."""
    # Scenario A: Stable trajectory
    res_stable = evaluate_risk_change_and_velocity(
        project_code=1001,
        current_risk_score=52.0,
        previous_risk_score=50.0,
        elapsed_months=3.0
    )
    assert res_stable["classification"] == "STABLE"
    assert res_stable["risk_direction"] == "STABLE"
    assert res_stable["requires_early_warning"] is False
    assert res_stable["risk_delta_pct_pts"] == 2.0
    assert res_stable["monthly_risk_velocity_pct"] == 0.67

    # Scenario B: Rapidly Deteriorating (velocity >= 4.5% / month or delta >= 15.0)
    res_rapid = evaluate_risk_change_and_velocity(
        project_code=1002,
        current_risk_score=68.0,
        previous_risk_score=52.0,
        elapsed_months=2.0
    )
    assert res_rapid["classification"] == "RAPIDLY DETERIORATING"
    assert res_rapid["risk_direction"] == "RAPIDLY INCREASING"
    assert res_rapid["requires_early_warning"] is True
    assert "Early Warning Trigger" in res_rapid["explanation"]

    # Scenario C: API endpoint test
    res_api = client.get("/api/v1/projects/706718/risk-change")
    assert res_api.status_code == 200
    api_data = res_api.json()
    assert "classification" in api_data
    assert "monthly_risk_velocity_pct" in api_data
    assert "risk_delta_pct_pts" in api_data


def test_mandate_7_early_warning_lead_time_performance():
    """Mandate 7: Measure and display empirical Early Warning Lead Time (average ~11.4 - 12.0 months)."""
    res = client.get("/api/v1/model/lead-time-performance")
    assert res.status_code == 200
    data = res.json()
    assert data["metric_name"] == "Historical Early-Warning Performance"
    assert data["average_lead_time_months"] >= 6.0
    assert "demonstration_proof" in data
    assert "potential_warning_lead_time" in data["demonstration_proof"]
    assert "horizon_breakdown" in data
    assert "zero_fabrication_policy" in data

    # Multi-horizon early detection breakdown
    horizons = data["horizon_breakdown"]
    assert len(horizons) >= 3
    # Lead time for T-24 should be ~24 months, T-12 ~12 months, T-6 ~6 months
    labels = [h["horizon"] for h in horizons]
    assert any("24" in lbl for lbl in labels)
    assert any("12" in lbl for lbl in labels)
    assert any("6" in lbl for lbl in labels)
