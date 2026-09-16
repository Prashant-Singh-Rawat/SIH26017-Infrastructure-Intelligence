"""
Pydantic v2 Request & Response Schemas — SIH26017
Enforces strict type validation, range constraints, forbidden extras, and sanitized errors.
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict

class StrictBaseModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

class PredictRequest(StrictBaseModel):
    sector_name: str = Field(..., min_length=2, max_length=120, description="Infrastructure sector name")
    line_ministry: str = Field(..., min_length=2, max_length=255, description="Responsible line ministry")
    original_cost_cr: float = Field(..., gt=0.0, le=1000000.0, description="Original sanctioned outlay in Crores (INR)")
    planned_end_year: Optional[int] = Field(2026, ge=2000, le=2050, description="Planned completion calendar year")
    planned_end_quarter: int = Field(2, ge=1, le=4, description="Planned completion fiscal quarter (1-4)")
    # Land Acquisition Stage Parameters (RFCTLARR Act 2013)
    project_code: Optional[int] = Field(None, description="Existing project code if evaluating catalog asset")
    project_name: Optional[str] = Field(None, max_length=255, description="Project Title")
    sub_sector: Optional[str] = Field(None, max_length=120, description="Project Sub-sector")
    implementing_agency: Optional[str] = Field(None, max_length=255, description="Executing / Implementing Agency")
    state: Optional[str] = Field(None, max_length=100, description="Geographic State")
    district: Optional[str] = Field(None, max_length=100, description="District location")
    project_location: Optional[str] = Field(None, max_length=255, description="Site location")
    project_type: Optional[str] = Field(None, max_length=100, description="Project categorization")
    project_priority: Optional[str] = Field(None, max_length=50, description="Strategic priority tier")
    project_stage: Optional[str] = Field(None, max_length=100, description="Current lifecycle phase")
    project_start_date: Optional[str] = Field(None, description="Official project sanction/start date")
    original_completion_date: Optional[str] = Field(None, description="Approved original completion date")
    revised_completion_date: Optional[str] = Field(None, description="Revised target completion date")
    current_reporting_date: Optional[str] = Field(None, description="Current telemetry submission date")
    revised_cost_cr: Optional[float] = Field(None, ge=0.0, description="Revised estimated capital cost")
    cumulative_expenditure_cr: Optional[float] = Field(None, ge=0.0, description="Cumulative financial outlay disbursed")
    expenditure_cr: Optional[float] = Field(None, ge=0.0, description="Cumulative financial outlay disbursed (alias)")
    physical_progress_pct: Optional[float] = Field(None, ge=0.0, le=100.0, description="Reported physical progress percentage")
    financial_progress_pct: Optional[float] = Field(None, ge=0.0, le=100.0, description="Reported financial expenditure percentage")
    
    land_required_acres: Optional[float] = Field(None, ge=0.0, le=1000000.0, description="Total land required in acres")
    land_acquired_pct: Optional[float] = Field(None, ge=0.0, le=100.0, description="Percentage of land acquired to date")
    compensation_disbursed_pct: Optional[float] = Field(None, ge=0.0, le=100.0, description="Percentage of compensation disbursed")
    active_legal_disputes: Optional[int] = Field(None, ge=0, le=5000, description="Active court stays or Section 64 dispute petitions")
    affected_families_count: Optional[int] = Field(None, ge=0, le=500000, description="Number of project-affected families requiring R&R")
    rehabilitation_package_cr: Optional[float] = Field(None, ge=0.0, le=100000.0, description="R&R package outlay in Crores")
    current_land_stage: Optional[str] = Field(None, max_length=64, description="Current statutory stage ID")

    # Granular Land & Institutional Intelligence Parameters
    govt_land_pct: Optional[float] = Field(None, ge=0.0, le=100.0, description="Government land share %")
    private_land_pct: Optional[float] = Field(None, ge=0.0, le=100.0, description="Private land share %")
    forest_land_pct: Optional[float] = Field(None, ge=0.0, le=100.0, description="Forest land share %")
    other_institutional_land_pct: Optional[float] = Field(None, ge=0.0, le=100.0, description="Other institutional land share %")
    villages_affected: Optional[int] = Field(None, ge=0, description="Number of revenue villages affected")
    land_parcels_count: Optional[int] = Field(None, ge=0, description="Total land survey parcels count")
    landowners_count: Optional[int] = Field(None, ge=0, description="Number of individual title owners")
    pending_compensation_amount: Optional[float] = Field(None, ge=0.0, description="Pending compensation in Crores")
    compensation_status: Optional[str] = Field(None, max_length=100, description="Compensation disbursement status")
    award_status: Optional[str] = Field(None, max_length=100, description="Section 23 Award status")
    possession_status: Optional[str] = Field(None, max_length=100, description="Section 38 Possession status")
    rr_status: Optional[str] = Field(None, max_length=100, description="R&R execution status")
    rr_completion_pct: Optional[float] = Field(None, ge=0.0, le=100.0, description="R&R package completion percentage")
    consent_requirement: Optional[int] = Field(None, ge=0, le=1, description="Whether statutory consent is mandated")
    consent_obtained_pct: Optional[float] = Field(None, ge=0.0, le=100.0, description="Consent obtained percentage")
    sia_status: Optional[str] = Field(None, max_length=100, description="Social Impact Assessment status")
    sia_completion_pct: Optional[float] = Field(None, ge=0.0, le=100.0, description="SIA completion percentage")
    preliminary_notification_status: Optional[str] = Field(None, max_length=100, description="Section 11 Notification status")
    declaration_status: Optional[str] = Field(None, max_length=100, description="Section 19 Declaration status")
    gazette_notification_status: Optional[str] = Field(None, max_length=100, description="Gazette notification status")
    pending_court_cases: Optional[int] = Field(None, ge=0, description="Number of active litigation petitions")
    stay_orders_count: Optional[int] = Field(None, ge=0, description="Number of active court stay orders")
    objections_count: Optional[int] = Field(None, ge=0, description="Section 15 objections count")
    grievances_pending: Optional[int] = Field(None, ge=0, description="Pending public grievances count")
    mutation_issues: Optional[int] = Field(None, ge=0, description="Pending mutation/title record rectifications")
    title_disputes: Optional[int] = Field(None, ge=0, description="Disputed land title claims")
    encumbrance_issues: Optional[int] = Field(None, ge=0, description="Active physical encumbrance issues")
    forest_clearance_dependency: Optional[str] = Field(None, max_length=200, description="Forest clearance dependency")
    utility_shifting_dependency: Optional[str] = Field(None, max_length=200, description="Utility shifting dependency")
    resettlement_dependency: Optional[str] = Field(None, max_length=200, description="Resettlement colony dependency")

    # Institutional Readiness Parameters
    ia_readiness: Optional[str] = Field(None, max_length=50, description="Implementing Agency readiness level")
    la_authority_readiness: Optional[str] = Field(None, max_length=50, description="Land Acquisition Authority readiness")
    district_admin_readiness: Optional[str] = Field(None, max_length=50, description="District Administration readiness")
    pending_approvals_count: Optional[int] = Field(None, ge=0, description="Number of pending statutory approvals")
    approval_dependency_count: Optional[int] = Field(None, ge=0, description="Total approval dependency count")
    inter_department_dependencies: Optional[int] = Field(None, ge=0, description="Inter-departmental friction points")
    inter_state_dependency: Optional[int] = Field(None, ge=0, le=1, description="Whether inter-state coordination required")
    inter_agency_dependency: Optional[int] = Field(None, ge=0, description="Inter-agency coordination dependency count")
    days_since_last_review: Optional[int] = Field(None, ge=0, description="Days elapsed since last project review")
    reporting_timeliness: Optional[str] = Field(None, max_length=50, description="Reporting timeliness rating")
    reporting_completeness: Optional[float] = Field(None, ge=0.0, le=100.0, description="Reporting completeness score")
    previous_delay_history: Optional[str] = Field(None, max_length=100, description="Previous delay track record")
    corrective_action_status: Optional[str] = Field(None, max_length=100, description="Corrective action status")
    escalation_status: Optional[str] = Field(None, max_length=100, description="Current administrative escalation level")

    # Forecast Eligibility Parameters
    historical_observations_count: Optional[int] = Field(None, ge=0, description="Available longitudinal observation count for temporal forecasting")
    insufficient_historical_data: Optional[bool] = Field(None, description="Explicit flag indicating insufficient historical data for temporal forecasting")

class SimulateRequest(StrictBaseModel):
    sector_name: str = Field(..., min_length=2, max_length=120, description="Infrastructure sector name")
    line_ministry: str = Field(..., min_length=2, max_length=255, description="Responsible line ministry")
    original_cost_cr: float = Field(..., gt=0.0, le=1000000.0, description="Original sanctioned outlay in Crores (INR)")
    planned_end_year: int = Field(..., ge=2000, le=2050, description="Planned completion calendar year")
    planned_end_quarter: int = Field(2, ge=1, le=4, description="Planned completion fiscal quarter (1-4)")
    fast_track_clearance: bool = Field(False, description="Apply single-window fast track clearance")
    advance_land_row: bool = Field(False, description="Apply advance 100% RoW possession")
    milestone_funding: bool = Field(False, description="Apply milestone tranche disbursement")
    # Land & Policy Intervention Levers
    resolve_disputes: bool = Field(False, description="Constitute Section 64 Lok Adalat fast-track tribunal / Special Arbitration")
    dbt_compensation_release: bool = Field(False, description="PFMS direct escrow compensation release")
    drone_possession_handover: bool = Field(False, description="Accelerated Section 38 drone boundary demarcation / Double-shift")
    increase_team_capacity: bool = Field(False, description="Augment SLAO and surveyor teams")
    accelerate_rr: bool = Field(False, description="Accelerate Section 31 R&R scheme")
    resolve_mutation: bool = Field(False, description="Weekend revenue mutation camps")
    resolve_inter_dept: bool = Field(False, description="PM GatiShakti NPG inter-ministerial resolution")
    prioritize_villages: bool = Field(False, description="Prioritize high-friction resistance villages")
    increase_monitoring: bool = Field(False, description="Bi-weekly Chief Secretary & PMG review")
    increase_review_freq: bool = Field(False, description="Increase administrative review frequency")
    accelerate_compensation: bool = Field(False, description="Expedite compensation processing")
    project_code: Optional[int] = Field(None, description="Optional project code for context")
    land_required_acres: Optional[float] = Field(None, ge=0.0, description="Land required in acres")
    land_acquired_pct: Optional[float] = Field(None, ge=0.0, le=100.0, description="Current land acquired %")
    active_legal_disputes: Optional[int] = Field(None, ge=0, description="Active disputes count")
    baseline_delay_days: Optional[float] = Field(None, ge=0.0, description="Optional baseline delay days override from project record")

class PolicySimulateRequest(StrictBaseModel):
    project_code: Optional[int] = Field(None, description="Optional project code for context")
    sector_name: Optional[str] = Field(None, max_length=120, description="Infrastructure sector name")
    line_ministry: Optional[str] = Field(None, max_length=255, description="Responsible line ministry")
    original_cost_cr: Optional[float] = Field(None, ge=0.0, le=1000000.0, description="Original sanctioned outlay in Crores")
    base_cost_cr: Optional[float] = Field(None, ge=0.0, le=1000000.0, description="Baseline cost in Crores")
    base_delay_days: Optional[float] = Field(None, ge=0.0, description="Baseline delay days")
    base_delay_probability: Optional[float] = Field(None, ge=0.0, le=1.0, description="Baseline delay probability")
    planned_end_year: Optional[int] = Field(2026, ge=2000, le=2050, description="Planned completion year")
    planned_end_quarter: Optional[int] = Field(2, ge=1, le=4, description="Planned quarter")
    interventions: Optional[Dict[str, bool]] = Field(default_factory=dict, description="Intervention toggles dict")
    fast_track_clearance: bool = Field(False, description="Apply single-window fast track clearance")
    advance_land_row: bool = Field(False, description="Apply advance 100% RoW possession")
    milestone_funding: bool = Field(False, description="Apply milestone tranche disbursement")
    resolve_disputes: bool = Field(False, description="Constitute Section 64 fast-track tribunal")
    dbt_compensation_release: bool = Field(False, description="PFMS direct escrow compensation release")
    drone_possession_handover: bool = Field(False, description="Accelerated Section 38 drone demarcation")
    increase_team_capacity: bool = Field(False, description="Augment SLAO and surveyor teams")
    team_capacity_augmentation: bool = Field(False, description="Augment SLAO and surveyor teams (alias)")
    accelerate_rr: bool = Field(False, description="Accelerate Section 31 R&R scheme")
    resolve_mutation: bool = Field(False, description="Weekend revenue mutation camps")
    revenue_mutation_camps: bool = Field(False, description="Weekend revenue mutation camps (alias)")
    resolve_inter_dept: bool = Field(False, description="PM GatiShakti NPG resolution")
    inter_department_clearance: bool = Field(False, description="PM GatiShakti NPG resolution (alias)")
    prioritize_villages: bool = Field(False, description="Prioritize high-friction resistance villages")
    village_grievance_camps: bool = Field(False, description="Prioritize high-friction resistance villages (alias)")
    increase_monitoring: bool = Field(False, description="Bi-weekly Chief Secretary review")
    increase_review_freq: bool = Field(False, description="Increase administrative review frequency")
    review_frequency: bool = Field(False, description="Review frequency (alias)")
    accelerate_compensation: bool = Field(False, description="Expedite compensation processing")
    land_required_acres: Optional[float] = Field(None, ge=0.0, description="Land required in acres")
    land_acquired_pct: Optional[float] = Field(None, ge=0.0, le=100.0, description="Current land acquired %")
    active_legal_disputes: Optional[int] = Field(None, ge=0, description="Active disputes count")
    baseline_delay_days: Optional[float] = Field(None, ge=0.0, description="Baseline delay days")

class EGoSDispatchPayload(StrictBaseModel):
    project_code: Optional[int] = Field(None, description="Project code")
    project_name: Optional[str] = Field(None, max_length=255, description="Project title")
    sector_name: Optional[str] = Field(None, max_length=120, description="Sector name")
    line_ministry: Optional[str] = Field(None, max_length=255, description="Line ministry")
    days_saved: int = Field(default=0, ge=0, description="Days recovered")
    cost_averted_cr: float = Field(default=0.0, ge=0.0, description="Cost escalation averted in Crores")
    selected_knobs: Optional[List[str]] = Field(default_factory=list, description="Selected policy intervention knobs")

class AlertAcknowledgeRequest(StrictBaseModel):
    notes: Optional[str] = Field(None, max_length=500, description="Officer audit or mitigation notes")
    status: str = Field("ACKNOWLEDGED", pattern="^(ACKNOWLEDGED|RESOLVED)$", description="Target alert status")

class AlertAssignRequest(StrictBaseModel):
    assigned_authority: str = Field(..., min_length=3, max_length=255, description="Assigned government officer or authority")
    assignment_notes: Optional[str] = Field(None, max_length=500, description="Assignment rationale and deadline directives")

class AlertCommentRequest(StrictBaseModel):
    comment_text: str = Field(..., min_length=3, max_length=1000, description="Officer note or audit comment")

class CreateAlertRequest(StrictBaseModel):
    project_code: int = Field(..., gt=0, description="Unique project code to associate alert with")
    severity: str = Field(..., pattern="^(CRITICAL|HIGH|MEDIUM|LOW)$", description="Alert severity level")
    reason: str = Field(..., min_length=5, max_length=500, description="Trigger reason and risk description")
    category: Optional[str] = Field("SCHEDULE_DELAY", max_length=120, description="Alert category")
    title: Optional[str] = Field(None, max_length=255, description="Brief alert title")
    assigned_authority: Optional[str] = Field("Project Monitoring Group (PMG)", max_length=255, description="Nodal monitoring body")

class SnapshotIngestPayload(StrictBaseModel):
    snapshot_id: str = Field(..., min_length=3, max_length=64, pattern="^[a-zA-Z0-9_-]+$", description="Unique alphanumeric snapshot identifier")
    snapshot_label: str = Field(..., min_length=3, max_length=120, description="Descriptive snapshot label")
    snapshot_date: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$", description="Snapshot date in YYYY-MM-DD format")
    csv_content: Optional[str] = Field(None, description="Raw CSV string content of the snapshot file")
    notes: Optional[str] = Field(None, max_length=500, description="Administrative ingestion notes")

class IssueStatusUpdateRequest(StrictBaseModel):
    status: str = Field(..., pattern="^(Open|Under Review|Resolved|OPEN|UNDER_REVIEW|RESOLVED)$", description="Remediation status")
    notes: Optional[str] = Field(None, max_length=500, description="Remediation notes")

class ErrorDetail(StrictBaseModel):
    code: str
    message: str
    request_id: Optional[str] = None
    details: Optional[Any] = None

class ErrorResponse(StrictBaseModel):
    error: ErrorDetail

class DataAuditRequest(StrictBaseModel):
    project_code: Optional[int] = Field(None, description="Optional project code to audit individually")
    checks_to_run: Optional[List[str]] = Field(default_factory=list, description="Specific audit checks to run")

class DataAuditResolutionRequest(StrictBaseModel):
    audit_id: int = Field(..., gt=0, description="Audit issue record ID")
    resolution_status: str = Field(..., pattern="^(RESOLVED|IGNORED_WITH_REASON)$", description="Target audit status")
    reason: str = Field(..., min_length=5, max_length=500, description="Audit resolution rationale")

