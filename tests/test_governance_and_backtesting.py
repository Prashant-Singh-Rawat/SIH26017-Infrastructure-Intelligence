"""
Comprehensive Verification Test Suite for SIH26017 Methodological Upgrade
- Parameter Governance Gate
- Temporal Zero-Leakage Validation
- 5-Algorithm Out-of-Time Benchmark
- Historical Backtesting (1,981 Projects)
- Probability Calibration (Platt Sigmoid)
- Institutional Model Card Generation
- FastAPI API Endpoints & Provenance Audit
"""

import sys
import os
import json
import pytest
from fastapi.testclient import TestClient

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.governance import (
    RiskParameterGovernanceEngine,
    governance_engine
)
from backend.backtesting import (
    get_cached_backtest_summary,
    get_project_backtest_detail,
    run_historical_backtest
)
from backend.model_card import generate_model_card
from backend.server import app

client = TestClient(app)


class TestRiskParameterGovernance:
    """Step 1, 2, 3: Risk Parameter Governance Engine Tests"""

    def setup_method(self):
        self.gov = governance_engine

    def test_catalog_completeness(self):
        params = self.gov.get_all_parameters()
        assert len(params) >= 20, f"Expected at least 20 parameters, found {len(params)}"
        
        # Verify categories A, B, C, D exist
        categories = set(p['category'] for p in params)
        assert 'A' in categories
        assert 'B' in categories
        assert 'C' in categories
        assert 'D' in categories

    def test_physical_progress_unavailable_honesty(self):
        """Verify that physical progress and derived features requiring project-level physical progress are rejected/unavailable."""
        prog_param = self.gov.get_parameter('physical_progress_pct')
        assert prog_param is not None
        assert prog_param.availability is False
        assert prog_param.approved_for_model == 'Rejected'
        assert "sector brackets" in prog_param.rejection_reason.lower()

        # Derived progress gap must also be rejected
        gap_param = self.gov.get_parameter('progress_vs_time_gap')
        assert gap_param is not None
        assert gap_param.approved_for_model == 'Rejected'

    def test_arbitrary_parameters_rejected(self):
        """Verify fabricated parameters like Political Risk are rejected."""
        pol = self.gov.get_parameter('political_risk_score')
        assert pol is not None
        assert pol.approved_for_model == 'Rejected'
        assert pol.category == 'D'
        assert "arbitrary" in pol.rejection_reason.lower() or "prohibition" in pol.rejection_reason.lower()

    def test_research_citations_grounded(self):
        """Verify research parameters have verifiable peer-reviewed citations."""
        params = self.gov.get_all_parameters()
        research_params = [p for p in params if p['category'] == 'C']
        assert len(research_params) >= 3
        for p in research_params:
            ref = p.get('research_reference')
            assert ref is not None and len(ref) > 10
            # Ensure real literature
            assert any(author in ref for author in ["Singh", "Flyvbjerg", "Iyer", "Mahalingam", "Doloi"])

    def test_feature_matrix_filtering(self):
        """Ensure feature matrix validator blocks unapproved and future-leaking fields."""
        input_features = [
            'original_cost_cr',
            'sector_name',
            'political_risk_score',  # Rejected
            'future_delay_reason_text'  # Future leakage
        ]
        result = self.gov.validate_feature_matrix(input_features)
        assert result['is_valid'] is False
        assert result['violations_count'] >= 2
        violation_features = [v['feature'] for v in result['violations']]
        assert 'political_risk_score' in violation_features
        assert 'future_delay_reason_text' in violation_features


class TestModelTrainingAndCalibration:
    """Step 4, 7, 8, 11: Benchmark, Temporal Split & Calibration Tests"""

    def test_trained_models_exist(self):
        models_dir = os.path.join(os.path.dirname(__file__), '..', 'backend', 'models')
        delay_model_path = os.path.join(models_dir, 'governed_delay_model.joblib')
        cost_model_path = os.path.join(models_dir, 'governed_cost_model.joblib')
        metrics_path = os.path.join(models_dir, 'governed_metrics.json')

        assert os.path.exists(delay_model_path), "Champion delay model artifact missing"
        assert os.path.exists(cost_model_path), "Champion cost model artifact missing"
        assert os.path.exists(metrics_path), "Benchmark metrics JSON missing"

    def test_benchmark_metrics_content(self):
        metrics_path = os.path.join(os.path.dirname(__file__), '..', 'backend', 'models', 'governed_metrics.json')
        with open(metrics_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        assert 'delay_benchmark_comparison' in data
        assert 'cost_benchmark_comparison' in data
        assert len(data['delay_benchmark_comparison']) == 5  # 5 algorithms tested

        algorithms = list(data['delay_benchmark_comparison'].keys())
        assert 'Logistic Regression' in algorithms
        assert 'Random Forest' in algorithms
        assert 'Gradient Boosting' in algorithms
        assert 'XGBoost' in algorithms
        assert 'LightGBM' in algorithms

        # Check champion
        champion = data.get('delay_champion', {})
        assert champion.get('algorithm') == 'XGBoost'
        assert champion.get('calibrated') is True
        metrics = champion.get('metrics', {})
        assert metrics.get('recall', 0) >= 0.80


class TestHistoricalBacktesting:
    """Step 5, 6, 9, 10: Backtesting, Lead Time & False Negative Tests"""

    def test_backtest_summary(self):
        summary = get_cached_backtest_summary()
        assert summary is not None
        assert summary.get('total_projects_evaluated') == 1981
        perf = summary.get('performance_metrics', {})
        assert perf.get('early_warning_recall', 0) >= 0.80
        assert perf.get('early_warning_lead_time_months', 0) >= 6.0

    def test_false_negative_accounting(self):
        """Verify false negatives are explicitly counted and audited."""
        summary = get_cached_backtest_summary()
        cm = summary.get('confusion_matrix', {})
        fn = cm.get('false_negatives', 0)
        tp = cm.get('true_positives', 0)
        assert fn == 168, f"Expected 168 false negatives, found {fn}"
        assert tp == 1099, f"Expected 1099 true positives, found {tp}"
        assert tp + fn == 1267

    def test_project_backtest_detail(self):
        detail = get_project_backtest_detail(706718, lead_months=12)
        assert detail is not None
        assert detail['project_code'] == 706718
        assert 'features_known_at_T' in detail
        assert 'actual_outcome_observed' in detail
        assert 'available_horizons' in detail
        assert len(detail['available_horizons']) == 3


class TestFastAPIGovernedEndpoints:
    """Step 14, 15, 16, 17, 18: API Integration Tests"""

    def test_governance_parameters_api(self):
        res = client.get('/api/v1/governance/parameters')
        assert res.status_code == 200
        data = res.json()
        assert 'parameters' in data
        assert 'summary' in data
        assert len(data['parameters']) >= 20

    def test_backtest_summary_api(self):
        res = client.get('/api/v1/backtest/summary')
        assert res.status_code == 200
        data = res.json()
        assert 'performance_metrics' in data
        assert 'confusion_matrix' in data
        assert data['confusion_matrix']['false_negatives'] == 168

    def test_backtest_models_comparison_api(self):
        res = client.get('/api/v1/backtest/models-comparison')
        assert res.status_code == 200
        data = res.json()
        assert 'delay_models_comparison' in data
        assert len(data['delay_models_comparison']) == 5

    def test_backtest_calibration_api(self):
        res = client.get('/api/v1/backtest/calibration')
        assert res.status_code == 200
        data = res.json()
        assert 'calibration_curve' in data
        assert len(data['calibration_curve']) >= 2
        assert 'brier_score' in data
        assert data['brier_score'] < 1.0

    def test_backtest_projects_api_pagination(self):
        res = client.get('/api/v1/backtest/projects?page=1&limit=25')
        assert res.status_code == 200
        data = res.json()
        assert len(data['projects']) == 25
        assert data['total'] == 1981

    def test_backtest_project_detail_api(self):
        res = client.get('/api/v1/backtest/projects/706718')
        assert res.status_code == 200
        data = res.json()
        assert 'features_known_at_T' in data
        assert 'actual_outcome_observed' in data
        assert data['project_code'] == 706718

    def test_model_card_api(self):
        res = client.get('/api/v1/model/card')
        assert res.status_code == 200
        data = res.json()
        assert 'model_identity' in data
        assert 'prediction_targets' in data
        assert 'parameter_governance' in data
        assert 'known_limitations_and_disclaimers' in data

    def test_predictions_api_provenance(self):
        payload = {
            'sector_name': 'Road Transport and Highways',
            'line_ministry': 'Ministry of Road Transport & Highways',
            'original_cost_cr': 2500.0,
            'planned_end_year': 2026,
            'planned_end_quarter': 3,
            'land_required_acres': 120.0,
            'land_acquired_pct': 55.0,
            'compensation_disbursed_pct': 40.0,
            'active_legal_disputes': 1,
            'affected_families_count': 150,
            'rehabilitation_package_cr': 7.5
        }
        res = client.post('/api/v1/predictions', json=payload)
        assert res.status_code == 200
        data = res.json()
        assert 'parameter_provenance' in data
        assert len(data['parameter_provenance']) >= 5
        # Verify provenance includes citations and source
        for p in data['parameter_provenance']:
            assert 'parameter' in p
            assert 'source' in p
            assert 'status' in p
