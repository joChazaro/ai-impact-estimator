# Implementation Plan: AI Impact Estimator for Software Development

**Branch**: `001-ai-impact-tracker` | **Date**: 2026-05-20 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/001-ai-impact-estimator/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

Build a lightweight tool that passively tracks AI interactions during software development and calculates multi-dimensional impact (financial cost, energy, carbon emissions, water consumption) without requiring workflow changes. The tool must have minimal performance footprint to avoid contributing to the problem it measures. Technical approach: IDE extension with local-first architecture, efficient event streaming, and pre-computed model profiles to minimize runtime computation.

## Technical Context

**Language/Version**: Python 3.11+ (for broad IDE extension support and scientific computation libraries)

**Primary Dependencies**: 
- IDE extension APIs (VS Code Extension API, JetBrains Plugin SDK)
- Lightweight event streaming (no heavy frameworks)
- JSON for data persistence (local file-based, no database overhead)
- Standard library for network operations (minimize external dependencies)

**Storage**: Local JSON files in `.ai-impact/` directory (no database, minimal I/O)

**Testing**: pytest (unit tests), pytest-asyncio (async tests), integration tests with mocked IDE APIs

**Target Platform**: Cross-platform IDE extensions (VS Code primary, JetBrains secondary)

**Project Type**: Library + IDE Extensions (core library with platform-specific adapters)

**Performance Goals**: 
- <10ms per AI interaction captured (imperceptible to developer)
- <50MB memory footprint during active 8-hour session
- <1ms impact calculation per interaction (pre-computed profiles)
- Real-time UI updates <1 second after interaction

**Constraints**: 
- MUST NOT introduce noticeable latency to AI interactions being measured
- MUST NOT consume significant developer machine resources (CPU <1%, RAM <100MB)
- MUST operate entirely offline after initial model profile download
- MUST NOT require external services or cloud dependencies for core functionality
- File system writes MUST be batched/async to avoid blocking main thread

**Scale/Scope**: 
- Support 10+ AI providers initially (Copilot, OpenAI, Anthropic, local models)
- Handle 500+ AI interactions per session efficiently
- Maintain 100+ model profiles in knowledge base
- Support sessions spanning 8-12 hours without degradation

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Code Quality Standards ✅ PASS
- **Architecture supports maintainability**: Modular design with clear separation (core library, IDE adapters, impact calculators)
- **Complexity limits**: Functions will be kept small (<50 lines), focus on single responsibility
- **Documentation requirements**: All public APIs will have comprehensive docstrings with examples
- **Type hints**: Python 3.11+ with full type hint coverage for all functions
- **No violations identified**

### Testing Excellence ✅ PASS
- **Test strategy defined**: 
  - Unit tests: Impact calculations, model profile lookups, phase detection logic
  - Integration tests: IDE event capture, end-to-end session tracking, report generation
  - Contract tests: IDE extension API boundaries, model profile data schemas
- **TDD approach confirmed**: Tests written first for all user stories (P1-P5)
- **Coverage targets set**: 80% minimum, 100% for critical calculation paths
- **No violations identified**

### User Experience Consistency ✅ PASS
- **User journeys mapped**: 5 prioritized user stories (P1-P5) with clear acceptance criteria
- **Error handling patterns defined**: Will follow "[What happened] → [Why it happened] → [How to fix it]" format
- **Accessibility requirements**: Real-time display must be screen-reader compatible, reports in markdown (universally accessible)
- **Zero-friction workflow**: Passive observation requires no manual input, respects existing developer workflow
- **No violations identified**

### Additional Constraint from User Input
- **Lightweight requirement**: Tool MUST have minimal impact on developer's AI consumption
- **Addressed by**: Local-first architecture, pre-computed model profiles, efficient event streaming, <1% CPU usage target
- **Performance budget**: <10ms capture overhead, <50MB memory, no network calls during runtime

**GATE RESULT: ✅ ALL CHECKS PASSED - Proceeding to Phase 0 Research**

## Project Structure

### Documentation (this feature)

```text
specs/001-ai-impact-estimator/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
│   ├── ide-extension-api.md
│   ├── model-profile-schema.md
│   └── session-report-format.md
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
src/
├── core/                # Core library (platform-agnostic)
│   ├── tracking/        # AI interaction tracking
│   ├── calculation/     # Impact calculation engine
│   ├── models/          # Data models and model profiles
│   ├── phase/           # Development phase detection
│   └── reporting/       # Report generation
├── extensions/          # IDE-specific adapters
│   ├── vscode/          # VS Code extension
│   ├── jetbrains/       # JetBrains plugin
│   └── common/          # Shared extension utilities
├── cli/                 # Command-line interface (for historical estimation)
└── data/                # Bundled model profiles and reference data

tests/
├── unit/                # Unit tests for core library
│   ├── test_tracking.py
│   ├── test_calculation.py
│   ├── test_models.py
│   ├── test_phase_detection.py
│   └── test_reporting.py
├── integration/         # Integration tests
│   ├── test_session_flow.py
│   ├── test_ide_capture.py
│   └── test_report_generation.py
└── contract/            # Contract tests
    ├── test_extension_api.py
    ├── test_model_profiles.py
    └── test_report_format.py

.ai-impact/              # Runtime data directory (created by tool)
├── sessions/            # Session data files
├── reports/             # Generated reports
└── config.json          # User configuration
```

**Structure Decision**: Single project with library + extensions architecture. Core library is platform-agnostic and contains all business logic (tracking, calculation, reporting). IDE-specific extensions are thin adapters that bridge IDE events to the core library. This enables code reuse across platforms while maintaining clean separation of concerns. CLI tool reuses core library for historical estimation feature.

## Phase 0: Research

See [research.md](research.md) for detailed findings on:
- IDE extension APIs for AI interaction capture
- AI model resource profiles (cost, energy, carbon, water)
- Phase detection strategies in spec-driven development
- Efficient event streaming patterns for minimal overhead
- Historical code analysis techniques for AI usage estimation
- Carbon intensity data sources and datacenter efficiency metrics

## Phase 1: Design & Contracts

**Completed Artifacts**:
- [data-model.md](data-model.md) - Core entities and relationships
- [contracts/ide-extension-api.md](contracts/ide-extension-api.md) - Extension-to-library contract
- [contracts/model-profile-schema.md](contracts/model-profile-schema.md) - Model profile JSON schema
- [contracts/session-report-format.md](contracts/session-report-format.md) - Report format specification
- [quickstart.md](quickstart.md) - Getting started guide

**Data Model Summary**:
- 8 core entities: AIInteraction, DevelopmentSession, ModelProfile, ImpactCalculation, DevelopmentPhase, FeatureAttribution, SessionReport, Configuration
- Append-only pattern for interactions (audit trail)
- Efficient in-memory + file-based storage (no database)
- Clear validation rules and state transitions

**API Contracts**:
- IDE Extension API: TypeScript interfaces for VS Code/JetBrains integration
- Model Profile Schema: JSON schema with validation rules
- Session Report Format: Markdown template with accessibility requirements

## Post-Phase 1 Constitution Re-Check

*GATE: Re-validate design decisions against constitution principles*

### Code Quality Standards ✅ PASS
- **Modular architecture confirmed**: Clear separation between core library (src/core/) and IDE adapters (src/extensions/)
- **Complexity management verified**: 
  - Impact calculations use pre-computed profiles (O(1) lookups)
  - Phase detection uses simple priority-based heuristics
  - No nested complexity >3 levels in any designed algorithm
- **API documentation planned**: All contracts specify comprehensive docstrings with examples
- **Type safety confirmed**: TypeScript for extensions, Python 3.11+ type hints for core library
- **No violations introduced**

### Testing Excellence ✅ PASS
- **Contract tests defined**: 
  - IDE extension API contract tests (10 test scenarios documented)
  - Model profile schema validation tests
  - Report format consistency tests
- **Integration test strategy confirmed**:
  - End-to-end session lifecycle tests
  - Real-time metric accuracy tests
  - Cross-platform extension tests
- **Coverage approach validated**: Critical paths (impact calculations, phase detection) will have 100% coverage as required
- **No violations introduced**

### User Experience Consistency ✅ PASS
- **Error handling patterns specified**: "[What happened] → [Why it happened] → [How to fix it]" format documented in contracts
- **Accessibility verified**:
  - Real-time status bar display (screen reader compatible)
  - Markdown reports (universal accessibility)
  - Keyboard navigation for all commands
- **Zero-friction workflow preserved**:
  - All operations non-blocking (<10ms)
  - No manual logging required
  - Auto-start on first AI interaction
- **Consistent patterns**: Report format standardized, contextual comparisons library defined
- **No violations introduced**

### Performance Budget Validation
- **Capture latency**: <1ms queuing + <5ms async processing = 6ms total ✅ (target: <10ms)
- **Memory footprint**: ~100 bytes/interaction × 500 interactions = 50KB + overhead = <20MB ✅ (target: <50MB)
- **CPU usage**: Async I/O + pre-computed profiles + batched writes = <0.5% avg ✅ (target: <1%)
- **Storage efficiency**: ~100KB per session uncompressed, <20KB compressed ✅ (minimal disk usage)

### Additional Design Validations
- **Local-first confirmed**: No network calls during runtime after initial setup
- **Offline operation**: Model profiles bundled, carbon intensity cached
- **Graceful degradation**: Unknown models fall back to conservative defaults
- **Extensibility**: Custom model profiles supported via config

**GATE RESULT: ✅ ALL CHECKS PASSED - Design validated, ready for Phase 2 (Task Generation)**

## Next Steps

1. **Task Generation** (`/speckit.tasks` command):
   - Generate actionable, dependency-ordered tasks based on this plan
   - Organize tasks by user story (P1-P5) for incremental MVP delivery
   - Include test tasks following TDD discipline (tests first)

2. **Implementation** (`/speckit.implement` command):
   - Execute tasks following TDD: write tests → verify failure → implement → verify pass
   - Maintain constitution compliance throughout
   - Generate session reports for tracking actual vs planned effort

3. **Validation**:
   - Verify performance targets (capture <10ms, memory <50MB, CPU <1%)
   - Validate phase detection accuracy (>75% target)
   - Test with real AI interactions and diverse development workflows
