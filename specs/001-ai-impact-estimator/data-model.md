# Data Model: AI Impact Estimator

**Feature**: AI Impact Estimator for Software Development  
**Branch**: 001-ai-impact-tracker  
**Date**: 2026-05-20

This document defines the core entities and their relationships for the AI Impact Estimator system.

---

## Core Entities

### AIInteraction

Represents a single use of AI assistance during development.

**Purpose**: Atomic unit of AI usage tracking - captures every AI request/response pair.

**Attributes**:
- `interaction_id`: Unique identifier (UUID)
- `timestamp`: ISO 8601 timestamp (UTC) when interaction occurred
- `type`: Enum[completion, chat, inline, refactor] - interaction type
- `model`: Model identifier (e.g., "gpt-4-turbo", "claude-3.5-sonnet")
- `vendor`: String (e.g., "openai", "anthropic", "github")
- `prompt_tokens`: Integer - tokens in request
- `completion_tokens`: Integer - tokens in response
- `total_tokens`: Integer - sum of prompt + completion
- `context`: Object containing:
  - `file_path`: String - file being edited when interaction occurred
  - `project_name`: String - active project/workspace name
  - `git_branch`: String (optional) - current git branch
- `phase`: Enum[specification, test-writing, implementation, debugging, refactoring, unknown] - detected development phase
- `phase_confidence`: Float (0.0-1.0) - confidence in phase detection
- `feature_id`: String (optional) - identifier for spec/feature being worked on

**Relationships**:
- Belongs to one `DevelopmentSession`
- References one `ModelProfile`
- Generates one `ImpactCalculation`
- May be attributed to one `FeatureAttribution`

**Validation Rules**:
- `timestamp` must be within session start/end bounds
- `prompt_tokens` and `completion_tokens` must be non-negative
- `total_tokens` must equal `prompt_tokens + completion_tokens`
- `phase_confidence` must be between 0.0 and 1.0
- `model` must exist in ModelProfile knowledge base

**State Transitions**: Immutable once created (append-only log pattern)

---

### DevelopmentSession

A continuous period of development work tracked by the tool.

**Purpose**: Aggregate AI usage data within a logical work period for reporting and analysis.

**Attributes**:
- `session_id`: Unique identifier (UUID)
- `start_time`: ISO 8601 timestamp when session began
- `end_time`: ISO 8601 timestamp when session ended (null if active)
- `status`: Enum[active, completed, abandoned] - session state
- `project_context`: Object containing:
  - `project_name`: String
  - `project_path`: String - absolute path to project root
  - `git_repository`: String (optional) - git remote URL
  - `git_branch`: String (optional) - active branch during session
- `configuration`: Object containing session-specific settings:
  - `carbon_intensity_g_per_kwh`: Float - regional grid carbon intensity
  - `carbon_intensity_source`: String - data source for carbon value
  - `datacenter_pue`: Float - assumed PUE for calculations
  - `water_per_kwh`: Float - assumed water usage rate
- `interactions`: Array[AIInteraction] - all AI interactions in session
- `aggregated_metrics`: Object containing cumulative totals:
  - `total_interactions`: Integer
  - `total_tokens`: Integer
  - `total_cost_usd`: Float
  - `total_energy_kwh`: Float
  - `total_carbon_kg_co2e`: Float
  - `total_water_liters`: Float

**Relationships**:
- Has many `AIInteraction` records
- Produces one `SessionReport`
- Contains many `DevelopmentPhase` periods

**Validation Rules**:
- `end_time` must be after `start_time` when present
- `status` must be 'active' if `end_time` is null
- `aggregated_metrics` must match sum of individual interaction impacts
- Session duration should not exceed 24 hours (warning threshold)

**State Transitions**:
- Created → active (on first AI interaction)
- active → completed (on explicit end or IDE close)
- active → abandoned (if no activity for >4 hours and tool restart)

---

### ModelProfile

Resource characteristics of a specific AI model.

**Purpose**: Enable accurate impact calculations by maintaining known resource profiles for AI models.

**Attributes**:
- `model_id`: String - canonical model identifier
- `vendor`: String - provider (openai, anthropic, google, etc.)
- `model_family`: String - model family (gpt-4, claude-3, llama-2, etc.)
- `version`: String - specific version identifier
- `pricing`: Object containing:
  - `input_cost_per_1m_tokens`: Float (USD)
  - `output_cost_per_1m_tokens`: Float (USD)
  - `currency`: String (default: "USD")
  - `effective_date`: ISO 8601 date - when pricing was last updated
- `energy_profile`: Object containing:
  - `kwh_per_1k_tokens_low`: Float - lower bound estimate
  - `kwh_per_1k_tokens_estimate`: Float - best estimate
  - `kwh_per_1k_tokens_high`: Float - upper bound estimate
  - `confidence`: Enum[high, medium, low] - confidence in estimates
- `datacenter_metrics`: Object containing:
  - `pue`: Float - Power Usage Effectiveness (default: 1.2)
  - `water_per_kwh`: Float - liters (default: 2.0)
- `metadata`: Object containing:
  - `max_context_tokens`: Integer
  - `capabilities`: Array[String] - feature flags
  - `last_updated`: ISO 8601 date
  - `data_sources`: Array[String] - references for estimates

**Relationships**:
- Referenced by many `AIInteraction` records
- Used by `ImpactCalculation` for calculations

**Validation Rules**:
- All cost values must be non-negative
- `kwh_per_1k_tokens_low` ≤ `kwh_per_1k_tokens_estimate` ≤ `kwh_per_1k_tokens_high`
- `pue` must be ≥ 1.0 (physically impossible to be lower)
- `effective_date` and `last_updated` must not be in the future

**State Transitions**: 
- Versioned updates (old profiles retained for historical accuracy)
- New profiles added as models are released
- Updates checked monthly via extension update mechanism

---

### ImpactCalculation

Result of processing an AI interaction through a model profile.

**Purpose**: Store calculated environmental and financial impact for each AI interaction.

**Attributes**:
- `calculation_id`: Unique identifier (UUID)
- `interaction_id`: Foreign key to AIInteraction
- `timestamp`: ISO 8601 timestamp when calculated
- `financial`: Object containing:
  - `cost_usd`: Float - total cost for this interaction
  - `cost_input_usd`: Float - cost of prompt tokens
  - `cost_output_usd`: Float - cost of completion tokens
- `energy`: Object containing:
  - `kwh_total`: Float - total energy (IT equipment + overhead)
  - `kwh_it_equipment`: Float - energy for computation only
  - `kwh_overhead`: Float - cooling/lighting/etc (from PUE)
  - `pue_used`: Float - PUE value applied
- `carbon`: Object containing:
  - `kg_co2e`: Float - total carbon emissions
  - `carbon_intensity_g_per_kwh`: Float - grid carbon intensity used
  - `carbon_intensity_source`: String - data source
  - `region`: String - geographic region for carbon intensity
- `water`: Object containing:
  - `liters_total`: Float - total water consumption
  - `liters_cooling`: Float - direct datacenter cooling
  - `liters_power_generation`: Float - indirect from power generation
  - `water_per_kwh_used`: Float - rate applied
- `confidence`: Object containing:
  - `overall_confidence`: Enum[high, medium, low]
  - `cost_confidence`: Enum[high, medium, low]
  - `energy_confidence`: Enum[high, medium, low]
  - `carbon_confidence`: Enum[high, medium, low]
  - `water_confidence`: Enum[high, medium, low]

**Relationships**:
- Belongs to one `AIInteraction`
- Uses one `ModelProfile` (via interaction)

**Validation Rules**:
- All numeric values must be non-negative
- `cost_usd` = `cost_input_usd` + `cost_output_usd`
- `kwh_total` = `kwh_it_equipment` × `pue_used`
- `kg_co2e` = `kwh_total` × `carbon_intensity_g_per_kwh` / 1000
- `liters_total` = `liters_cooling` + `liters_power_generation`
- Confidence levels must match ModelProfile confidence where applicable

**State Transitions**: Immutable once calculated (for audit trail)

---

### DevelopmentPhase

A stage in the spec-driven development cycle within a session.

**Purpose**: Enable phase-based impact reporting by tracking when phases start/end.

**Attributes**:
- `phase_id`: Unique identifier (UUID)
- `session_id`: Foreign key to DevelopmentSession
- `phase_type`: Enum[specification, test-writing, implementation, debugging, refactoring, other]
- `start_time`: ISO 8601 timestamp when phase began
- `end_time`: ISO 8601 timestamp when phase ended (null if current)
- `detection_signals`: Array[Object] - what triggered phase detection:
  - `signal_type`: Enum[commit_message, test_state, file_pattern, temporal]
  - `signal_value`: String - actual signal content
  - `confidence`: Float (0.0-1.0) - signal confidence
- `interactions_in_phase`: Array[UUID] - interaction IDs during this phase
- `aggregated_metrics`: Object containing phase totals:
  - `total_interactions`: Integer
  - `total_tokens`: Integer
  - `total_cost_usd`: Float
  - `total_energy_kwh`: Float
  - `total_carbon_kg_co2e`: Float
  - `total_water_liters`: Float

**Relationships**:
- Belongs to one `DevelopmentSession`
- Contains many `AIInteraction` records (via time overlap)

**Validation Rules**:
- `end_time` must be after `start_time` when present
- Phase must not overlap with other phases in same session (one phase at a time)
- `interactions_in_phase` must all have timestamps within phase time range
- `aggregated_metrics` must match sum of interactions in phase

**State Transitions**:
- Created → active (when phase detected)
- active → completed (when different phase detected or session ends)

---

### FeatureAttribution

Association between AI interactions and specific work items (specs/features).

**Purpose**: Enable feature-level impact reporting to answer "which parts of the codebase cost the most to build with AI?"

**Attributes**:
- `attribution_id`: Unique identifier (UUID)
- `session_id`: Foreign key to DevelopmentSession
- `feature_identifier`: String - spec/feature name (e.g., "001-ai-impact-estimator")
- `detection_method`: Enum[git_branch, file_path, spec_marker, manual]
- `confidence`: Float (0.0-1.0) - confidence in attribution
- `context`: Object containing:
  - `git_branch`: String (optional) - branch associated with feature
  - `spec_file_path`: String (optional) - path to spec.md
  - `active_files`: Array[String] - files being edited
- `time_ranges`: Array[Object] - when this feature was being worked on:
  - `start_time`: ISO 8601 timestamp
  - `end_time`: ISO 8601 timestamp
- `interactions_attributed`: Array[UUID] - interaction IDs for this feature
- `aggregated_metrics`: Object containing feature totals:
  - `total_interactions`: Integer
  - `total_tokens`: Integer
  - `total_cost_usd`: Float
  - `total_energy_kwh`: Float
  - `total_carbon_kg_co2e`: Float
  - `total_water_liters`: Float

**Relationships**:
- Belongs to one `DevelopmentSession`
- References many `AIInteraction` records

**Validation Rules**:
- `confidence` must be between 0.0 and 1.0
- `interactions_attributed` must all be from same session
- Time ranges must not overlap within same attribution
- `aggregated_metrics` must match sum of attributed interactions

**State Transitions**: Updated continuously as new interactions are attributed

---

### SessionReport

Markdown document summarizing a development session.

**Purpose**: Human-readable summary of AI impact for a completed session.

**Attributes**:
- `report_id`: Unique identifier (UUID)
- `session_id`: Foreign key to DevelopmentSession
- `generated_at`: ISO 8601 timestamp when report was generated
- `report_format_version`: String - schema version (e.g., "1.0.0")
- `file_path`: String - where report is saved (relative to project)
- `content_sections`: Object describing what's included:
  - `has_summary`: Boolean
  - `has_phase_breakdown`: Boolean
  - `has_feature_breakdown`: Boolean
  - `has_contextual_comparisons`: Boolean
  - `has_raw_data`: Boolean
- `metadata`: Object containing:
  - `project_name`: String
  - `session_duration_hours`: Float
  - `report_generator_version`: String - tool version

**Relationships**:
- Belongs to one `DevelopmentSession`
- Derived from many `AIInteraction`, `DevelopmentPhase`, `FeatureAttribution` records

**Validation Rules**:
- `generated_at` must be after session `end_time`
- `file_path` must be valid relative path
- Report file must exist at specified path

**State Transitions**: Immutable once generated (historical record)

---

### Configuration

User and team preferences for the AI Impact Estimator.

**Purpose**: Store customizable settings that affect impact calculations and reporting.

**Attributes**:
- `version`: String - config schema version
- `user_preferences`: Object containing:
  - `region`: String - geographic region for carbon intensity
  - `carbon_intensity_override_g_per_kwh`: Float (optional) - manual override
  - `datacenter_pue_override`: Float (optional) - custom PUE value
  - `water_per_kwh_override`: Float (optional) - custom water rate
- `report_preferences`: Object containing:
  - `output_format`: Enum[markdown, json, html] (default: markdown)
  - `output_directory`: String - where to save reports (default: ".ai-impact/reports/")
  - `include_contextual_comparisons`: Boolean (default: true)
  - `include_raw_data`: Boolean (default: false)
  - `auto_generate_on_session_end`: Boolean (default: true)
- `impact_thresholds`: Object containing warning thresholds:
  - `max_cost_per_session_usd`: Float (optional) - warn if exceeded
  - `max_carbon_per_session_kg`: Float (optional) - warn if exceeded
  - `max_interactions_per_session`: Integer (optional) - warn if exceeded
- `notification_preferences`: Object containing:
  - `show_real_time_display`: Boolean (default: true)
  - `notify_on_threshold_exceeded`: Boolean (default: true)
  - `update_frequency_seconds`: Integer (default: 1)
- `privacy`: Object containing:
  - `collect_telemetry`: Boolean (default: false)
  - `anonymize_project_names`: Boolean (default: false)

**Relationships**: Global configuration, not tied to specific entities

**Validation Rules**:
- All override values must be positive
- `output_directory` must be valid path
- `update_frequency_seconds` must be ≥ 1

**State Transitions**: Updated by user through settings UI or config file edits

---

## Entity Relationships Diagram

```
DevelopmentSession (1) ─────┬─── (N) AIInteraction
       │                    │
       │                    └─── (1) ImpactCalculation
       │                             │
       │                             └─── uses ─── (1) ModelProfile
       │
       ├─── (N) DevelopmentPhase
       │
       ├─── (N) FeatureAttribution
       │
       └─── (1) SessionReport

Configuration (global singleton)
```

---

## Data Storage Strategy

### Session Data (Active Session)
- **Format**: JSON
- **Location**: `.ai-impact/sessions/session-{session_id}.json`
- **Write Pattern**: Append-only for interactions, atomic updates for aggregates
- **Size**: ~100-200 bytes per interaction × 500 interactions = 50-100KB

### Historical Data (Completed Sessions)
- **Format**: Compressed JSON (gzip)
- **Location**: `.ai-impact/sessions/archive/YYYY/MM/session-{date}.json.gz`
- **Retention**: Configurable (default: 1 year)
- **Size**: ~10-20KB per session (compressed)

### Model Profiles (Knowledge Base)
- **Format**: JSON
- **Location**: Bundled in extension at `src/data/model-profiles.json`
- **Updates**: Via extension updates or manual refresh command
- **Size**: ~2-3KB per model × 100 models = 200-300KB

### Configuration
- **Format**: JSON with comments (JSON5)
- **Location**: `.ai-impact/config.json`
- **Defaults**: Embedded in extension, user overrides saved locally
- **Size**: <5KB

### Session Reports
- **Format**: Markdown
- **Location**: `.ai-impact/reports/session-{date}.md`
- **Generation**: On-demand or automatic at session end
- **Size**: 5-15KB per report

---

## Data Validation & Integrity

### Append-Only Pattern
AIInteraction and ImpactCalculation are immutable once created. This ensures:
- Audit trail for compliance
- No data corruption from concurrent writes
- Historical accuracy preserved

### Aggregation Consistency
All `aggregated_metrics` objects are computed from source data, never manually set:
- DevelopmentSession aggregates = sum of all interactions
- DevelopmentPhase aggregates = sum of interactions in phase time range
- FeatureAttribution aggregates = sum of attributed interactions

### Validation on Write
- JSON schema validation before persisting
- Referential integrity checks (e.g., model_id exists in profiles)
- Constraint validation (e.g., timestamps in order, non-negative values)

---

## Performance Considerations

### In-Memory Data Structure
Active session data kept in memory for fast access:
- Current session: Full object graph
- Recent history: Last 500 interactions
- Older data: Loaded on-demand from disk

### Indexing Strategy
- Interactions indexed by timestamp for phase detection
- Interactions indexed by feature_id for attribution queries
- File-based storage = no database overhead

### Query Patterns
1. **Real-time display**: Sum of all interactions in current session
2. **Phase breakdown**: Group interactions by phase_type, sum metrics
3. **Feature attribution**: Filter interactions by feature_id, sum metrics
4. **Historical analysis**: Load archived sessions, aggregate across time

---

## Future Extensions

### Team Aggregation (Future)
- Export session data to shared backend
- Aggregate metrics across team members
- Compare individual vs team averages

### ML-Enhanced Phase Detection (Future)
- Train model on labeled session data
- Store trained model alongside profiles
- Fallback to rule-based if model unavailable

### Custom Model Profiles (Future)
- User-submitted model profiles
- Community-maintained profile registry
- Validation and trust scoring for submissions

---

**Data Model Complete**: All entities defined with clear validation rules and relationships.
