# Feature Specification: AI Impact Estimator for Software Development

**Feature Branch**: `001-ai-impact-tracker`

**Created**: 2026-05-20

**Status**: Draft

**Input**: User description: "I want to build a tool that automatically tracks and reports the real-world impact of using AI assistance during software development, so that developers and their teams can understand the true cost of AI-assisted development across environmental, resource, and financial dimensions without having to think about it or change the way they work."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Passive AI Interaction Tracking (Priority: P1)

A developer installs the AI Impact Estimator and continues their normal workflow using their preferred AI coding assistant. Without any manual logging, annotation, or workflow changes, the tool silently observes every AI interaction - chat messages, code completions, inline suggestions, and refactoring requests. At any point, the developer can view their cumulative AI usage.

**Why this priority**: This is the foundation of the entire system. Without passive observation, nothing else can function. It delivers immediate value by simply showing "you made X AI requests today" which is useful even before impact calculations are added.

**Independent Test**: Can be fully tested by installing the tool, making various AI interactions through different coding assistants, and verifying the tool accurately counts and records each interaction without requiring any manual input from the developer.

**Acceptance Scenarios**:

1. **Given** a developer has the tool installed and is using GitHub Copilot, **When** they accept 5 code completions and send 3 chat messages, **Then** the tool records 8 AI interactions with metadata (timestamp, model, token counts)
2. **Given** a developer is working across multiple IDE windows, **When** they use AI assistance in each window, **Then** all interactions are captured in a single unified tracking session
3. **Given** a developer works offline for part of their session, **When** they reconnect and sync, **Then** all locally-captured AI interactions are included in the session data
4. **Given** a developer uses multiple AI providers in one session (Copilot and Claude), **When** they interact with both, **Then** each interaction is correctly attributed to its respective provider and model

---

### User Story 2 - Real-Time Impact Calculation (Priority: P2)

While a developer works, a non-intrusive status indicator shows continuously updated totals: tokens used, dollars spent, kWh consumed, carbon emitted, and water used. The developer glances at this indicator periodically to understand their current session's cumulative impact without interrupting their flow.

**Why this priority**: Real-time visibility enables conscious decision-making during development. A developer might realize they're making excessive AI queries for trivial tasks and self-correct their behavior, leading to both cost savings and environmental benefits.

**Independent Test**: Can be tested by monitoring the status indicator while making AI requests. The numbers should increment immediately after each interaction, and calculations should reflect the specific model being used (e.g., GPT-4 vs GPT-3.5 should show different per-token costs).

**Acceptance Scenarios**:

1. **Given** a developer has made 10 AI requests totaling 50,000 tokens, **When** they view the real-time indicator, **Then** they see accurate cumulative totals for cost (~$2.50), energy (~0.5 kWh), carbon (~0.25 kg CO2e), and water (~2.5 L)
2. **Given** a developer switches from GPT-3.5 to GPT-4, **When** they make subsequent requests, **Then** the real-time calculations reflect the higher resource profile of GPT-4
3. **Given** a developer's session has been active for 3 hours, **When** they check the indicator, **Then** the display remains responsive and accurate even with hundreds of tracked interactions
4. **Given** a developer is working in a region with high grid carbon intensity, **When** calculations are made, **Then** carbon emissions reflect the regional grid profile configured in their settings

---

### User Story 3 - Session End Report (Priority: P3)

At the end of a development session, the developer closes their IDE or explicitly ends the session. The tool generates a comprehensive markdown report saved in the project directory showing: total session impact, impact broken down by development phase (spec writing, test writing, implementation, refactoring), and human-readable contextual comparisons (e.g., "Equivalent to driving X miles" or "Powering a laptop for Y hours").

**Why this priority**: Session reports create accountability and historical context. Teams can review impact over time, identify patterns, and make informed decisions about AI usage policies. The human-readable comparisons make abstract numbers tangible.

**Independent Test**: Can be tested by completing a development session with varied activities, triggering report generation, and verifying the output file contains accurate totals, phase breakdowns, and contextual comparisons that match the real-time tracking data.

**Acceptance Scenarios**:

1. **Given** a developer completes a 2-hour session with 50 AI interactions, **When** the session ends, **Then** a markdown report is generated showing total tokens (200K), cost ($10), energy (2 kWh), carbon (1 kg CO2e), water (10 L), and contextual comparisons
2. **Given** a session included work across multiple development phases, **When** the report is generated, **Then** impact is broken down by phase showing which phase consumed the most resources
3. **Given** a developer wants to review past sessions, **When** they examine the project directory, **Then** each session report is clearly dated and named, allowing easy historical comparison
4. **Given** a session report is generated, **When** a non-technical stakeholder reads it, **Then** the contextual comparisons make the impact understandable without technical knowledge of tokens or kWh

---

### User Story 4 - Phase-Aware Impact Attribution (Priority: P4)

The tool automatically detects which development phase is active based on observable signals: file patterns (specs vs tests vs implementation), test execution results (failing → passing), git commit messages, and time patterns. Each AI interaction is tagged with the detected phase, enabling reports to show "you spent 60% of your AI budget on making failing tests pass" or "refactoring consumed 2x more AI than initial implementation."

**Why this priority**: Phase attribution provides actionable insights beyond raw totals. Teams can identify whether AI is most helpful during struggling phases (debugging failing tests) versus refinement, informing training and best practices.

**Independent Test**: Can be tested by following a complete spec-driven development workflow - writing a spec, creating failing tests, implementing code to pass tests, then refactoring - and verifying each phase is correctly detected and all AI interactions in that phase are properly tagged.

**Acceptance Scenarios**:

1. **Given** a developer is editing a file matching `*spec*.md` pattern, **When** they use AI assistance, **Then** the interaction is tagged with phase: "specification"
2. **Given** a developer runs tests that fail, then uses AI to fix code, then tests pass, **When** they review the phase timeline, **Then** AI interactions during the failing period are tagged "test-driven implementation"
3. **Given** a developer makes commits with "refactor:" prefix, **When** they use AI during this work, **Then** interactions are tagged "refactoring"
4. **Given** a session report shows phase breakdown, **When** a developer reviews it, **Then** they see clear insights like "80% of AI usage occurred during debugging phase vs 20% during feature implementation"

---

### User Story 5 - Historical Estimation for Existing Repos (Priority: P5)

A developer clones an existing repository suspected of being developed with AI assistance. They run the estimation tool which analyzes commit history, code patterns, commit message styles, and timestamps to retroactively estimate likely AI usage and its impact. A report is generated showing estimated impact ranges with confidence intervals.

**Why this priority**: Many projects are already underway or complete. Historical estimation enables impact assessment of past work and provides baseline data for organizations establishing AI usage policies. However, this is valuable only after the core tracking system is proven.

**Independent Test**: Can be tested by running the estimation tool on a known repository with documented AI usage, comparing the estimates to actual usage (where available), and verifying confidence intervals appropriately reflect uncertainty.

**Acceptance Scenarios**:

1. **Given** a developer runs the estimator on a repository with 6 months of commits, **When** the analysis completes, **Then** a report estimates total impact ranges (e.g., "50K-150K tokens, $25-$75, 5-15 kWh") with confidence levels for each estimate
2. **Given** a repository shows patterns typical of AI-assisted development (rapid commits, consistent code style, explanatory comments), **When** estimated, **Then** higher confidence and higher estimated usage is reported
3. **Given** a repository shows minimal AI indicators, **When** estimated, **Then** low estimated usage with low-to-medium confidence is reported
4. **Given** an estimation report is generated, **When** reviewed, **Then** it clearly explains which signals were used for estimation and why confidence is rated at its specific level

---

### Edge Cases

- What happens when a developer uses an unknown/custom AI model?
  - System makes best-effort estimate based on similar known models, displays confidence level as "Low - Model Unknown", and invites user to contribute model profile data
  
- How does the system handle network interruptions during an AI interaction?
  - Interaction is marked as "incomplete", token counts are estimated from request data if response is unavailable, uncertainty is flagged in reports
  
- What happens when multiple developers on a team work on the same codebase?
  - Each developer's local tool tracks their own interactions independently; team aggregation requires explicit export/import or shared backend (future enhancement)
  
- How does the tool handle extremely long sessions (8+ hours)?
  - Sessions are automatically segmented into logical chunks (configurable, default 4 hours) while maintaining continuity for reporting purposes
  
- What happens when a developer works in a region where carbon intensity data is unavailable?
  - System uses global average carbon intensity with clearly marked confidence level as "Medium - Regional Data Unavailable"
  
- How are AI interactions attributed when a developer switches between multiple projects in one session?
  - Tool detects workspace/project changes based on working directory and git repository context, attributes interactions to the active project at the time

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST passively observe and record all AI interactions (completions, chat, inline suggestions, refactorings) without requiring manual developer input
- **FR-002**: System MUST extract metadata from each AI interaction including timestamp, model identifier, token counts (prompt and completion), and interaction type
- **FR-003**: System MUST calculate financial cost for each interaction based on current pricing for the specific AI model used
- **FR-004**: System MUST calculate energy consumption (kWh) for each interaction accounting for both client-side and datacenter-side computation
- **FR-005**: System MUST calculate carbon emissions (kg CO2e) based on energy consumption and regional grid carbon intensity
- **FR-006**: System MUST calculate water consumption (liters) based on datacenter cooling requirements for the model and location
- **FR-007**: System MUST provide real-time display of cumulative session metrics that updates within 1 second of each AI interaction
- **FR-008**: System MUST detect current development phase based on observable signals (file patterns, test results, commit messages, time patterns)
- **FR-009**: System MUST attribute each AI interaction to the current development phase (specification, test writing, implementation, debugging, refactoring, other)
- **FR-010**: System MUST attribute each AI interaction to the specific spec, feature, or work item being developed
- **FR-011**: System MUST generate a markdown report at session end containing total impact metrics, phase breakdown, feature breakdown, and contextual comparisons
- **FR-012**: System MUST save session reports in the project repository (default location: `.ai-impact/reports/`)
- **FR-013**: System MUST maintain a knowledge base of AI model resource profiles (token costs, energy per token, datacenter efficiency metrics)
- **FR-014**: System MUST provide human-readable contextual comparisons for impact metrics (e.g., "equivalent to X miles driven", "Y hours of laptop usage")
- **FR-015**: System MUST support multiple AI providers (GitHub Copilot, OpenAI, Anthropic, local models) through pluggable integrations
- **FR-016**: System MUST make best-effort estimates for unknown AI models and clearly communicate confidence levels
- **FR-017**: System MUST allow configuration of regional grid carbon intensity, output format preferences, and impact threshold warnings
- **FR-018**: System MUST work with default configuration - no setup required to start tracking
- **FR-019**: System MUST provide historical estimation capability that analyzes existing repositories for likely AI usage patterns
- **FR-020**: System MUST generate historical estimation reports with confidence intervals reflecting uncertainty in retroactive analysis
- **FR-021**: System MUST handle network interruptions gracefully, marking incomplete interactions and providing fallback estimates
- **FR-022**: System MUST detect project/workspace changes and attribute interactions to the correct project context
- **FR-023**: System MUST persist session data locally to prevent data loss if the IDE crashes
- **FR-024**: System MUST allow developers to manually start/stop sessions and manually trigger report generation

### Key Entities

- **AI Interaction**: Represents a single use of AI assistance - includes timestamp, model identifier, token counts, interaction type (completion/chat/inline/refactor), associated file/context, development phase tag, feature attribution
- **Development Session**: A continuous period of development work - includes start time, end time, list of AI interactions, aggregated impact metrics, active project context
- **Model Profile**: Resource characteristics of a specific AI model - includes model identifier, token costs (prompt/completion), energy per token, datacenter efficiency factor, water per token, confidence level for estimates
- **Impact Calculation**: Result of processing an AI interaction through model profile - includes financial cost, energy consumed (client + datacenter), carbon emitted, water consumed, calculation confidence level
- **Development Phase**: A stage in the spec-driven development cycle - includes phase name (specification/test-writing/implementation/debugging/refactoring/other), detection signals, time range within session
- **Feature Attribution**: Association between AI interactions and specific work - includes feature/spec identifier, file paths, commit references, aggregated impact for that feature
- **Session Report**: Markdown document summarizing development session - includes total metrics, phase breakdown, feature breakdown, contextual comparisons, session metadata
- **Configuration**: User and team preferences - includes regional carbon intensity, output format, impact thresholds, notification preferences, default report location

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Developers can install and use the tool without reading documentation - tracking begins automatically on first AI interaction
- **SC-002**: Tool captures 99%+ of AI interactions across supported providers with zero manual logging required
- **SC-003**: Real-time impact display updates within 1 second of each AI interaction with no perceptible performance impact on IDE
- **SC-004**: Impact calculations for known models are accurate within ±5% of actual resource consumption based on published model specifications
- **SC-005**: Session reports generate in under 3 seconds for sessions containing up to 500 AI interactions
- **SC-006**: Developers can understand session impact without technical knowledge of tokens or kWh - contextual comparisons make numbers intuitive
- **SC-007**: Phase detection accuracy ≥75% (target 85%) when validated against manually-labeled development sessions
- **SC-008**: Historical estimation on known AI-developed repositories produces estimates within 2x of actual usage (when actual data is available for validation)
- **SC-009**: Tool remains responsive during 8+ hour sessions with continuous AI usage, with memory consumption staying under 100MB (design target: <50MB per plan.md; 100MB is maximum acceptable threshold with safety margin)
- **SC-010**: Configuration changes take effect immediately without requiring IDE restart
- **SC-011**: Teams reviewing session reports can identify which development phases and features consumed the most AI resources within 5 minutes of reading the report
- **SC-012**: 90% of developers can successfully configure regional carbon intensity and customize report format on first attempt without consulting documentation

## Assumptions

- Developers are using supported IDEs (VS Code, JetBrains IDEs, or other environments with extension APIs that expose AI interaction events)
- AI providers expose sufficient metadata through their APIs to extract token counts and model identifiers
- Developers have file system write permissions in their project directories to save reports
- Internet connectivity is available for initial model profile downloads, though offline operation is supported after initial setup
- Regional carbon intensity data is available from public sources (IEA, EIA) for most development regions
- Developers are working on git-initialized repositories when feature attribution is desired (feature attribution degrades gracefully without git)
- Teams using this tool have legal and ethical permission to track AI usage metrics (no privacy violations)
- AI model pricing remains relatively stable - significant price changes may require model profile updates
- Datacenter efficiency metrics are estimated from public sources - actual values vary by provider and location
- Historical estimation is best-effort and should not be used for precise accounting, only directional insights
- Developers are comfortable with session reports being saved in their project repositories (no sensitive data concerns)
- The tool operates as a local IDE extension or background process - no cloud service dependency for core functionality
