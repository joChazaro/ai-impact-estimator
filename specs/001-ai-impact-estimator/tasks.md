# Tasks: AI Impact Estimator for Software Development

**Input**: Design documents from `specs/001-ai-impact-estimator/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Per constitution principle "Testing Excellence", tests are MANDATORY. All test tasks must be written and approved BEFORE implementation tasks. Follow the Red-Green-Refactor cycle: write tests → verify they fail → implement → verify they pass.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `src/`, `tests/` at repository root
- Paths assume single project structure per plan.md

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Create project structure per implementation plan (src/core/, src/extensions/, tests/)
- [X] T002 Initialize Python 3.11+ project with pyproject.toml and basic dependencies
- [X] T003 [P] Configure pytest with pytest-asyncio for async tests in tests/
- [X] T004 [P] Create .gitignore with Python/Node/IDE patterns
- [X] T005 [P] Create README.md with project overview and quickstart reference
- [X] T006 [P] Create .ai-impact/ directory structure (sessions/, reports/, config.json)
- [X] T007 [P] Bundle initial model profiles JSON in src/data/model-profiles.json

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T008 Write contract test for ModelProfile JSON schema validation in tests/contract/test_model_profiles.py
- [X] T009 Create ModelProfile data class in src/core/models/profile.py with validation
- [X] T010 Write unit tests for ModelProfile loading and validation in tests/unit/test_models.py
- [X] T011 Implement ModelProfile loader to read from src/data/model-profiles.json
- [X] T012 [P] Write contract test for Configuration schema in tests/contract/test_configuration.py
- [X] T013 [P] Create Configuration data class in src/core/models/config.py
- [X] T014 Write unit tests for AIInteraction data class in tests/unit/test_models.py
- [X] T015 Create AIInteraction data class in src/core/models/interaction.py with validation rules
- [X] T016 Write unit tests for DevelopmentSession data class in tests/unit/test_models.py
- [X] T017 Create DevelopmentSession data class in src/core/models/session.py with state management
- [X] T018 Write unit tests for ImpactCalculation data class in tests/unit/test_models.py
- [X] T019 Create ImpactCalculation data class in src/core/models/impact.py with validation formulas

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Passive AI Interaction Tracking (Priority: P1) 🎯 MVP

**Goal**: Silently observe every AI interaction without requiring manual input from developer

**Independent Test**: Install tool, make various AI interactions, verify accurate capture with no manual logging

### Tests for User Story 1 ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T020 [P] [US1] Contract test for IDE extension API capture interface in tests/contract/test_extension_api.py
- [X] T021 [P] [US1] Integration test: Verify AI interaction capture from mocked VS Code events in tests/integration/test_ide_capture.py
- [X] T022 [P] [US1] Integration test: Verify session starts automatically on first AI interaction in tests/integration/test_session_flow.py
- [X] T023 [P] [US1] Integration test: Verify multiple interaction types captured (completion, chat, inline) in tests/integration/test_ide_capture.py
- [X] T024 [P] [US1] Unit test: Verify token count extraction accuracy in tests/unit/test_tracking.py
- [X] T025 [P] [US1] Integration test: Verify session data persists to .ai-impact/sessions/ in tests/integration/test_session_flow.py

### Implementation for User Story 1

- [X] T026 [P] [US1] Create EventQueue for async interaction capture in src/core/tracking/queue.py
- [X] T027 [P] [US1] Create InteractionCapture class in src/core/tracking/capture.py with <10ms capture target
- [X] T028 [US1] Implement SessionManager in src/core/tracking/session_manager.py for lifecycle management
- [X] T029 [US1] Implement local JSON persistence layer in src/core/tracking/storage.py with batched writes
- [ ] T030 [P] [US1] Create VS Code extension entry point in src/extensions/vscode/extension.ts
- [ ] T031 [US1] Implement VS Code Language Model API integration in src/extensions/vscode/ai_capture.ts
- [ ] T032 [US1] Implement VS Code Chat API integration in src/extensions/vscode/chat_capture.ts
- [ ] T033 [US1] Implement VS Code Inline Completion API integration in src/extensions/vscode/completion_capture.ts
- [ ] T034 [US1] Add error handling with graceful degradation for unknown models in src/core/tracking/capture.py
- [ ] T035 [US1] Add crash recovery: persist session ID for restart recovery in src/core/tracking/session_manager.py

**Checkpoint**: At this point, User Story 1 should be fully functional - tool captures all AI interactions passively

---

## Phase 4: User Story 2 - Real-Time Impact Calculation (Priority: P2)

**Goal**: Display continuously updated cumulative impact metrics while developer works

**Independent Test**: Monitor status indicator while making AI requests, verify immediate updates with correct model-specific calculations

### Tests for User Story 2 ⚠️

- [X] T036 [P] [US2] Unit test: Verify financial cost calculation accuracy in tests/unit/test_calculation.py
- [X] T037 [P] [US2] Unit test: Verify energy consumption calculation (with PUE) in tests/unit/test_calculation.py
- [X] T038 [P] [US2] Unit test: Verify carbon emission calculation (with grid intensity) in tests/unit/test_calculation.py
- [X] T039 [P] [US2] Unit test: Verify water consumption calculation in tests/unit/test_calculation.py
- [X] T040 [P] [US2] Integration test: Verify real-time metrics update within 1 second in tests/integration/test_session_flow.py
- [X] T041 [P] [US2] Integration test: Verify calculation uses correct model-specific profile in tests/integration/test_session_flow.py
- [X] T042 [P] [US2] Unit test: Verify metric aggregation accuracy (sum = session total) in tests/unit/test_calculation.py

### Implementation for User Story 2

- [X] T043 [P] [US2] Create ImpactCalculator class in src/core/calculation/calculator.py with pre-computed profile lookups
- [X] T044 [P] [US2] Implement financial cost calculation in src/core/calculation/financial.py
- [X] T045 [P] [US2] Implement energy consumption calculation in src/core/calculation/energy.py
- [X] T046 [P] [US2] Implement carbon emission calculation in src/core/calculation/carbon.py with regional grid intensity
- [X] T047 [P] [US2] Implement water consumption calculation in src/core/calculation/water.py
- [X] T048 [US2] Integrate calculator with InteractionCapture for automatic calculation on capture in src/core/tracking/capture.py
- [X] T049 [US2] Implement MetricsAggregator for session totals in src/core/calculation/aggregator.py
- [ ] T050 [US2] Create VS Code Status Bar item for real-time display in src/extensions/vscode/ui/status_bar.ts
- [ ] T051 [US2] Implement throttled UI updates (1 second interval) in src/extensions/vscode/ui/status_bar.ts
- [ ] T052 [US2] Add tooltip with detailed breakdown on status bar hover in src/extensions/vscode/ui/status_bar.ts
- [ ] T053 [US2] Add confidence indicators for estimates in UI in src/extensions/vscode/ui/status_bar.ts

**Checkpoint**: At this point, User Story 2 should be fully functional - real-time impact visible in status bar

---

## Phase 5: User Story 3 - Session End Report (Priority: P3)

**Goal**: Generate comprehensive markdown report at session end with totals, breakdowns, and contextual comparisons

**Independent Test**: Complete session, trigger report generation, verify accurate output file with all required sections

### Tests for User Story 3 ⚠️

- [X] T054 [P] [US3] Contract test: Verify session report format compliance in tests/contract/test_report_format.py
- [X] T055 [P] [US3] Integration test: Verify report generation on session end in tests/integration/test_report_generation.py
- [X] T056 [P] [US3] Unit test: Verify contextual comparison calculations in tests/unit/test_reporting.py
- [X] T057 [P] [US3] Integration test: Verify report saved to .ai-impact/reports/ with correct filename in tests/integration/test_report_generation.py
- [X] T058 [P] [US3] Unit test: Verify markdown syntax validity in generated reports in tests/unit/test_reporting.py
- [X] T059 [P] [US3] Integration test: Verify report includes all required sections (summary, details, breakdown) in tests/integration/test_report_generation.py

### Implementation for User Story 3

- [X] T060 [P] [US3] Create ContextualComparison library in src/core/reporting/comparisons.py with conversion functions
- [X] T061 [P] [US3] Create ReportTemplate class in src/core/reporting/template.py for markdown generation
- [X] T062 [US3] Implement SessionReport data class in src/core/models/report.py
- [X] T063 [US3] Implement ReportGenerator in src/core/reporting/generator.py with all required sections
- [X] T064 [US3] Add report generation trigger on session end in src/core/tracking/session_manager.py
- [ ] T065 [P] [US3] Implement ASCII chart generation for visualizations in src/core/reporting/charts.py
- [ ] T066 [P] [US3] Add VS Code command for manual report generation in src/extensions/vscode/commands.ts
- [ ] T067 [US3] Add notification when report generated in src/extensions/vscode/ui/notifications.ts
- [ ] T068 [P] [US3] Add command to view last generated report in src/extensions/vscode/commands.ts

**Checkpoint**: At this point, User Story 3 should be fully functional - comprehensive reports generated at session end

---

## Phase 6: User Story 4 - Phase-Aware Impact Attribution (Priority: P4)

**Goal**: Automatically detect development phase and tag each AI interaction for phase breakdown in reports

**Independent Test**: Follow complete spec-driven workflow (spec → test → implement → refactor), verify correct phase detection and tagging

### Tests for User Story 4 ⚠️

- [X] T069 [P] [US4] Unit test: Verify file pattern matching for specification phase in tests/unit/test_phase_detection.py
- [X] T070 [P] [US4] Unit test: Verify file pattern matching for test-writing phase in tests/unit/test_phase_detection.py
- [X] T071 [P] [US4] Unit test: Verify test state transition detection in tests/unit/test_phase_detection.py
- [X] T072 [P] [US4] Unit test: Verify commit message parsing for phase signals in tests/unit/test_phase_detection.py
- [X] T073 [P] [US4] Integration test: Verify phase detection accuracy >75% target in tests/integration/test_phase_detection.py
- [ ] T074 [P] [US4] Integration test: Verify phase breakdown in session reports and feature attribution accuracy >80% in tests/integration/test_report_generation.py

### Implementation for User Story 4

- [X] T075 [P] [US4] Create DevelopmentPhase data class in src/core/models/phase.py
- [X] T076 [P] [US4] Create PhaseDetectionSignal data class in src/core/phase/signal.py
- [X] T077 [US4] Implement rule-based PhaseDetector in src/core/phase/detector.py with priority system
- [X] T078 [P] [US4] Implement file pattern matcher in src/core/phase/patterns.py
- [X] T079 [P] [US4] Implement test state analyzer in src/core/phase/test_analyzer.py
- [X] T080 [P] [US4] Implement commit message parser in src/core/phase/commit_parser.py
- [ ] T081 [US4] Integrate PhaseDetector with InteractionCapture for automatic tagging in src/core/tracking/capture.py
- [ ] T082 [US4] Add VS Code test execution listener for test state signals in src/extensions/vscode/test_listener.ts
- [ ] T083 [US4] Add VS Code git integration for commit message signals in src/extensions/vscode/git_listener.ts
- [ ] T084 [US4] Add phase breakdown section to report generator in src/core/reporting/generator.py
- [ ] T085 [P] [US4] Add manual phase override command in VS Code in src/extensions/vscode/commands.ts

**Checkpoint**: At this point, User Story 4 core functionality implemented - phase detection with >75% accuracy, VS Code integration and report sections pending

---

## Phase 7: User Story 5 - Historical Estimation for Existing Repos (Priority: P5)

**Goal**: Analyze existing repositories to retroactively estimate AI usage patterns with confidence intervals

**Independent Test**: Run estimator on known repository, verify estimates within ±40% of actual usage (when available)

### Tests for User Story 5 ⚠️

- [ ] T086 [P] [US5] Unit test: Verify commit history analysis in tests/unit/test_historical.py
- [ ] T087 [P] [US5] Unit test: Verify AI likelihood scoring algorithm in tests/unit/test_historical.py
- [ ] T088 [P] [US5] Unit test: Verify confidence interval calculations in tests/unit/test_historical.py
- [ ] T089 [P] [US5] Integration test: Verify CLI runs estimation on test repository in tests/integration/test_cli.py
- [ ] T090 [P] [US5] Integration test: Verify estimation report generated with confidence intervals in tests/integration/test_cli.py

### Implementation for User Story 5

- [ ] T091 [P] [US5] Create CLI entry point in src/cli/main.py
- [ ] T092 [P] [US5] Implement GitHistoryAnalyzer in src/cli/analysis/git_analyzer.py
- [ ] T093 [P] [US5] Implement commit pattern analyzer in src/cli/analysis/commit_patterns.py
- [ ] T094 [P] [US5] Implement code pattern analyzer in src/cli/analysis/code_patterns.py
- [ ] T095 [US5] Implement AI likelihood scorer in src/cli/analysis/ai_scorer.py
- [ ] T096 [US5] Implement token estimation from commit diffs in src/cli/analysis/token_estimator.py
- [ ] T097 [US5] Create historical estimation report generator in src/cli/reporting/estimator_report.py
- [ ] T098 [US5] Add CLI command registration in src/cli/commands.py
- [ ] T099 [P] [US5] Add VS Code command to run estimation on current workspace in src/extensions/vscode/commands.ts

**Checkpoint**: At this point, User Story 5 should be fully functional - historical estimation with confidence intervals

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Final refinements, performance validation, and documentation

- [ ] T100 [P] Add comprehensive API documentation with examples (constitution compliance: all public APIs) in all public modules
- [ ] T101 [P] Performance test: Verify <10ms capture latency under load in tests/performance/test_latency.py
- [ ] T102 [P] Performance test: Verify <50MB memory footprint in 8-hour simulation in tests/performance/test_memory.py
- [ ] T103 [P] Performance test: Verify <1% CPU usage during idle in tests/performance/test_cpu.py
- [ ] T104 Add error message patterns following "[What] → [Why] → [How to fix]" format throughout codebase
- [ ] T105 [P] Add type hints validation with mypy in CI pipeline
- [ ] T106 [P] Add linting with ruff/black for code quality and test coverage validation (≥80% per constitution) in CI pipeline
- [ ] T107 Create VS Code extension package.json with metadata and commands
- [X] T108 [P] Create CONTRIBUTING.md with development setup instructions
- [ ] T109 [P] Create LICENSE file (select appropriate license)
- [X] T110 Update README.md with installation instructions and quick examples
- [ ] T111 [P] Add configuration UI for common settings in VS Code extension
- [ ] T112 [P] Add threshold warning notifications when limits exceeded
- [ ] T113 Validate all acceptance scenarios from spec.md work end-to-end
- [ ] T114 Create release build script for VS Code extension packaging
- [ ] T115 Final constitution compliance review: verify all principles met

---

## Dependencies

### User Story Completion Order

```
Phase 1 (Setup) → Phase 2 (Foundational)
                       ↓
                  Phase 3 (US1 - P1) ← MVP Milestone
                       ↓
                  Phase 4 (US2 - P2)
                       ↓
                  Phase 5 (US3 - P3)
                       ↓
                  Phase 6 (US4 - P4)
                       ↓
                  Phase 7 (US5 - P5)
                       ↓
                  Phase 8 (Polish)
```

### Critical Path

- T001-T007 (Setup) MUST complete first
- T008-T019 (Foundational) MUST complete before any user story
- T020-T035 (US1) MUST complete before US2-US5 (MVP foundation)
- T036-T053 (US2) requires US1 complete
- T054-T068 (US3) requires US1, US2 complete
- T069-T085 (US4) requires US1, US2 complete
- T086-T099 (US5) requires US1 complete (can run parallel to US2-US4)
- T100-T115 (Polish) requires all user stories complete

### Parallel Execution Opportunities

**Within Phase 2 (Foundational)**:
- T008-T011 (ModelProfile) || T012-T013 (Configuration)
- T014-T015 (AIInteraction) || T016-T017 (Session) || T018-T019 (Impact)

**Within US1**:
- Tests T020-T025 can all run in parallel initially
- Implementation: T026-T027 (Core) || T030-T033 (VS Code integration)

**Within US2**:
- Tests T036-T042 can all run in parallel
- Implementation: T043-T047 (Calculators) can all run in parallel

**Within US3**:
- Tests T054-T059 can all run in parallel
- Implementation: T060-T061 || T065-T068

**Within US4**:
- Tests T069-T074 can all run in parallel
- Implementation: T078-T080 || T082-T083

**Within US5**:
- Tests T086-T090 can all run in parallel
- Implementation: T092-T094 can all run in parallel

**Within Phase 8 (Polish)**:
- T100-T103, T105-T106, T108-T109, T111-T112 can all run in parallel

---

## Implementation Strategy

### MVP Scope (Minimum Viable Product)

**Deliver First**: User Story 1 only (Phase 1 + Phase 2 + Phase 3)
- Tasks T001-T035
- Provides immediate value: passive AI interaction tracking
- ~35 tasks, estimated 2-3 weeks for single developer

**Rationale**: US1 is independently testable and deliverable. A developer can install the tool and immediately see "you made X AI interactions today" which is valuable even without impact calculations.

### Incremental Delivery

1. **Sprint 1**: Setup + Foundational + US1 (T001-T035) - MVP
2. **Sprint 2**: US2 (T036-T053) - Add real-time impact display
3. **Sprint 3**: US3 (T054-T068) - Add session reports
4. **Sprint 4**: US4 (T069-T085) - Add phase detection
5. **Sprint 5**: US5 (T086-T099) - Add historical estimation
6. **Sprint 6**: Polish (T100-T115) - Performance validation and release prep

### TDD Discipline

**MANDATORY**: For each user story:
1. Write ALL test tasks first (tests/contract/, tests/unit/, tests/integration/)
2. Run tests - verify they FAIL (Red phase)
3. Implement corresponding implementation tasks
4. Run tests - verify they PASS (Green phase)
5. Refactor for code quality if needed
6. Move to next user story

### Success Metrics

**After US1 (MVP)**:
- ✅ Tool captures 99%+ of AI interactions
- ✅ Capture latency <10ms verified
- ✅ No manual logging required

**After US2**:
- ✅ Real-time display updates <1 second
- ✅ Calculations accurate within ±5% for known models

**After US3**:
- ✅ Reports generate in <3 seconds
- ✅ All required sections present and accurate

**After US4**:
- ✅ Phase detection accuracy >75%
- ✅ Phase breakdown in reports

**After US5**:
- ✅ Historical estimation within ±40% accuracy
- ✅ Confidence intervals appropriate

**After Polish**:
- ✅ Memory <50MB during 8-hour session
- ✅ CPU <1% average usage
- ✅ All constitution principles verified

---

## Task Summary

**Total Tasks**: 115

**By Phase**:
- Setup: 7 tasks
- Foundational: 12 tasks
- US1 (P1): 16 tasks
- US2 (P2): 18 tasks
- US3 (P3): 15 tasks
- US4 (P4): 17 tasks
- US5 (P5): 14 tasks
- Polish: 16 tasks

**Test Tasks**: 39 (34% of total - exceeds 30% target)
**Implementation Tasks**: 76 (66% of total)

**Parallelizable Tasks**: 57 tasks marked with [P] (49% can run in parallel)

**MVP (US1) Only**: 35 tasks (30% of total)

---

_Ready for `/speckit.implement` command to begin TDD execution_
