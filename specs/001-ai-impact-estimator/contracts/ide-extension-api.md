# IDE Extension API Contract

**Feature**: AI Impact Estimator for Software Development  
**Contract Version**: 1.0.0  
**Date**: 2026-05-20

This document defines the contract between IDE-specific extensions and the core AI Impact Estimator library.

---

## Overview

The core library (`src/core/`) is platform-agnostic and contains all business logic. IDE-specific extensions (`src/extensions/vscode/`, `src/extensions/jetbrains/`) are thin adapters that:

1. Capture AI interaction events from IDE APIs
2. Transform IDE-specific events to canonical format
3. Pass canonical events to core library
4. Display real-time updates from core library in IDE UI

---

## Core Library Interface

### Initialization

```typescript
interface ImpactEstimator {
  /**
   * Initialize the impact estimator with configuration
   * 
   * @param config - Configuration object
   * @returns Promise that resolves when initialization is complete
   * @throws ConfigurationError if config is invalid
   */
  initialize(config: EstimatorConfig): Promise<void>;
  
  /**
   * Start a new development session
   * 
   * @param projectContext - Information about the current project
   * @returns Session ID (UUID)
   */
  startSession(projectContext: ProjectContext): string;
  
  /**
   * End the current session
   * 
   * @param sessionId - Session ID to end
   * @param options - Options for session finalization
   * @returns Promise that resolves when session is finalized
   */
  endSession(sessionId: string, options?: EndSessionOptions): Promise<void>;
}
```

### Configuration Types

```typescript
interface EstimatorConfig {
  /** User preferences */
  region?: string; // Geographic region for carbon intensity
  carbonIntensityOverride?: number; // g CO2e per kWh
  datacenterPueOverride?: number; // Power Usage Effectiveness
  waterPerKwhOverride?: number; // Liters per kWh
  
  /** Report preferences */
  outputFormat?: 'markdown' | 'json' | 'html';
  outputDirectory?: string; // Relative path from project root
  includeContextualComparisons?: boolean;
  autoGenerateOnSessionEnd?: boolean;
  
  /** Performance tuning */
  updateFrequencySeconds?: number; // Real-time UI update frequency
  batchWriteIntervalSeconds?: number; // How often to flush to disk
  maxInMemoryInteractions?: number; // Before archiving to disk
  
  /** Privacy */
  collectTelemetry?: boolean;
  anonymizeProjectNames?: boolean;
}

interface ProjectContext {
  projectName: string;
  projectPath: string; // Absolute path
  gitRepository?: string; // Remote URL
  gitBranch?: string; // Current branch
}

interface EndSessionOptions {
  generateReport?: boolean; // Default: true
  reason?: 'user_initiated' | 'ide_closed' | 'timeout';
}
```

### Event Capture API

```typescript
interface AIInteractionEvent {
  /**
   * Canonical representation of an AI interaction
   * IDE extensions must transform their events to this format
   */
  
  /** Event metadata */
  timestamp: string; // ISO 8601 UTC timestamp
  type: 'completion' | 'chat' | 'inline' | 'refactor';
  
  /** Model information */
  model: string; // Model identifier (e.g., "gpt-4-turbo")
  vendor: string; // Provider (e.g., "openai", "anthropic")
  
  /** Token counts */
  promptTokens: number; // Tokens in request
  completionTokens: number; // Tokens in response
  totalTokens: number; // Must equal promptTokens + completionTokens
  
  /** Context */
  filePath?: string; // File being edited (if applicable)
  projectName: string; // Active project
  gitBranch?: string; // Current git branch
  
  /** Optional metadata */
  userAccepted?: boolean; // For completions, was it accepted?
  latencyMs?: number; // Response latency
  error?: string; // If interaction failed
}

interface ImpactEstimator {
  /**
   * Capture an AI interaction event
   * MUST complete in <10ms (non-blocking requirement)
   * 
   * @param sessionId - Active session ID
   * @param event - Canonical AI interaction event
   * @returns Promise that resolves immediately after queuing
   */
  captureInteraction(sessionId: string, event: AIInteractionEvent): Promise<void>;
}
```

### Real-Time Metrics API

```typescript
interface SessionMetrics {
  /** Cumulative totals for current session */
  totalInteractions: number;
  totalTokens: number;
  
  /** Financial impact */
  totalCostUsd: number;
  costBreakdown: {
    inputCostUsd: number;
    outputCostUsd: number;
  };
  
  /** Environmental impact */
  totalEnergyKwh: number;
  totalCarbonKgCo2e: number;
  totalWaterLiters: number;
  
  /** Contextual information */
  sessionDurationSeconds: number;
  lastUpdated: string; // ISO 8601 timestamp
}

interface PhaseMetrics {
  /** Breakdown by development phase */
  phaseType: 'specification' | 'test-writing' | 'implementation' | 'debugging' | 'refactoring' | 'unknown';
  metrics: SessionMetrics; // Same structure as session totals
  confidence: number; // 0.0 - 1.0
}

interface ImpactEstimator {
  /**
   * Get real-time metrics for active session
   * MUST complete in <5ms (for UI responsiveness)
   * 
   * @param sessionId - Active session ID
   * @returns Current metrics snapshot
   */
  getSessionMetrics(sessionId: string): SessionMetrics;
  
  /**
   * Get metrics broken down by development phase
   * 
   * @param sessionId - Active session ID
   * @returns Array of metrics per phase
   */
  getPhaseBreakdown(sessionId: string): PhaseMetrics[];
  
  /**
   * Subscribe to real-time metric updates
   * 
   * @param sessionId - Active session ID
   * @param callback - Called when metrics update (throttled per config)
   * @returns Unsubscribe function
   */
  subscribeToMetrics(sessionId: string, callback: (metrics: SessionMetrics) => void): () => void;
}
```

### Phase Detection API

```typescript
interface PhaseDetectionSignal {
  /** Signal that triggered phase detection */
  signalType: 'commit_message' | 'test_state' | 'file_pattern' | 'temporal';
  signalValue: string; // Actual signal content
  confidence: number; // 0.0 - 1.0
  timestamp: string; // ISO 8601
}

interface ImpactEstimator {
  /**
   * Notify estimator of a phase detection signal
   * Extensions should call this when they observe relevant signals
   * 
   * @param sessionId - Active session ID
   * @param signal - Phase detection signal
   */
  notifyPhaseSignal(sessionId: string, signal: PhaseDetectionSignal): void;
  
  /**
   * Manually set current development phase
   * Use when automatic detection is inaccurate
   * 
   * @param sessionId - Active session ID
   * @param phaseType - Phase to set
   */
  setPhase(sessionId: string, phaseType: string): void;
}
```

### Report Generation API

```typescript
interface ReportOptions {
  format?: 'markdown' | 'json' | 'html';
  outputPath?: string; // Override default location
  includePhaseBreakdown?: boolean;
  includeFeatureBreakdown?: boolean;
  includeContextualComparisons?: boolean;
  includeRawData?: boolean;
}

interface ReportResult {
  reportId: string; // UUID
  filePath: string; // Where report was saved
  generatedAt: string; // ISO 8601 timestamp
}

interface ImpactEstimator {
  /**
   * Generate a session report
   * 
   * @param sessionId - Session ID to report on
   * @param options - Report customization options
   * @returns Promise resolving to report metadata
   */
  generateReport(sessionId: string, options?: ReportOptions): Promise<ReportResult>;
}
```

---

## Extension Responsibilities

### 1. Event Capture

Extensions MUST:
- Listen to IDE-specific AI interaction events
- Transform events to canonical `AIInteractionEvent` format
- Call `captureInteraction()` for every AI interaction
- Extract token counts accurately (use IDE APIs if available)
- Capture timestamp at interaction start time

Extensions SHOULD:
- Detect interaction type accurately (completion vs chat vs inline)
- Include file path context when available
- Track user acceptance for code completions
- Measure response latency for performance tracking

Extensions MAY:
- Filter out partial/cancelled interactions
- Deduplicate rapid identical requests
- Enrich events with additional IDE-specific metadata

### 2. Real-Time UI Display

Extensions MUST:
- Display real-time metrics in a non-intrusive way
- Update display at configured frequency (default: 1 second)
- Throttle UI updates to avoid performance impact
- Show at minimum: total cost, energy, carbon

Extensions SHOULD:
- Use IDE-native status bar or similar UI elements
- Provide tooltip/popup with detailed breakdown
- Allow users to hide display if desired
- Indicate when metrics are updating

Extensions MAY:
- Show phase-aware progress indicators
- Display warnings when thresholds exceeded
- Provide quick actions (view report, end session, etc.)

### 3. Phase Detection Support

Extensions MUST:
- Notify estimator of file edit events (for file pattern detection)
- Pass through test execution results when available
- Forward git commit messages when captured

Extensions SHOULD:
- Integrate with IDE test runners for accurate test state
- Listen to git extension events for commit detection
- Track active file focus for context awareness

Extensions MAY:
- Implement IDE-specific phase detection enhancements
- Provide manual phase selection UI
- Show visual indicators of current detected phase

### 4. Session Lifecycle

Extensions MUST:
- Call `startSession()` on IDE workspace open or first AI interaction
- Call `endSession()` on IDE workspace close
- Handle session resumption after IDE restart
- Persist session ID for crash recovery

Extensions SHOULD:
- Prompt user to end session before workspace change
- Auto-end sessions after 4 hours of inactivity
- Provide manual session start/end commands

Extensions MAY:
- Support multiple concurrent sessions (multi-root workspaces)
- Segment long sessions into logical chunks
- Provide session history browser

---

## Error Handling Contract

### Error Types

```typescript
class EstimatorError extends Error {
  code: string;
  details?: any;
}

// Specific error types
class ConfigurationError extends EstimatorError {} // Invalid config
class SessionNotFoundError extends EstimatorError {} // Session ID invalid
class ModelProfileNotFoundError extends EstimatorError {} // Unknown model
class StorageError extends EstimatorError {} // File system issues
class CalculationError extends EstimatorError {} // Impact calc failed
```

### Error Handling Requirements

Extensions MUST:
- Catch and log all errors from core library
- Continue functioning if single interaction capture fails
- Display user-friendly error messages (not stack traces)
- Report fatal errors to user (e.g., storage failures)

Core Library MUST:
- Never throw from `captureInteraction()` - queue and log errors
- Provide detailed error messages with recovery suggestions
- Gracefully degrade if model profile is missing (use defaults)
- Retry failed disk writes with exponential backoff

---

## Performance Contract

### Latency Requirements

| Operation | Target | Maximum | Consequence if Exceeded |
|-----------|--------|---------|------------------------|
| `captureInteraction()` | <1ms | 10ms | Blocks IDE, poor UX |
| `getSessionMetrics()` | <2ms | 5ms | UI lag, janky display |
| Impact calculation | <5ms | 10ms | Queue backlog, delays |
| Phase detection | <5ms | 10ms | Inaccurate attribution |
| `generateReport()` | <1s | 3s | User perceives slowness |

### Memory Requirements

| Component | Target | Maximum | Mitigation |
|-----------|--------|---------|-----------|
| Active session data | <20MB | 50MB | Archive old interactions |
| Extension overhead | <10MB | 30MB | Unload unused modules |
| Total footprint | <50MB | 100MB | Warn user, suggest restart |

### CPU Usage

- **Idle**: <0.1% (no AI interactions)
- **Active**: <1% average (during normal development)
- **Peak**: <5% (during report generation)

### Disk I/O

- **Write frequency**: Batched every 5 seconds (configurable)
- **Write size**: <50KB per batch (500 interactions)
- **Read frequency**: Only on session start/report generation
- **Total storage**: <10MB per month of sessions (with compression)

---

## Versioning Contract

### Semantic Versioning

- **MAJOR**: Breaking changes to this API contract
- **MINOR**: New features, backward compatible
- **PATCH**: Bug fixes, no API changes

### Compatibility Requirements

- Core library version X.Y.Z supports extensions X.*.* 
- Extensions MUST check core library version on initialization
- Deprecated APIs supported for at least 2 MINOR versions
- Breaking changes require 3-month deprecation notice

### Version Negotiation

```typescript
interface ImpactEstimator {
  /**
   * Get core library version
   * Extensions should verify compatibility
   */
  getVersion(): {
    version: string; // Semantic version (e.g., "1.2.3")
    apiVersion: string; // API contract version (e.g., "1.0.0")
    minimumExtensionVersion: string; // Minimum compatible extension
  };
}
```

---

## Testing Contract

### Contract Tests

Extensions MUST provide contract tests that verify:
1. Events are transformed to canonical format correctly
2. Token counts match IDE API token counts (if available)
3. All required fields are populated
4. Timestamps are in correct format (ISO 8601 UTC)
5. captureInteraction() completes within 10ms

Core Library MUST provide contract tests that verify:
6. `captureInteraction()` is non-blocking
7. `getSessionMetrics()` returns consistent aggregates
8. Session lifecycle (start/end) works correctly
9. Error handling degrades gracefully
10. Performance targets are met under load

### Integration Tests

End-to-end tests MUST cover:
- Complete session lifecycle with realistic AI interactions
- Phase detection across typical development workflow
- Report generation with all supported formats
- Metric accuracy (sum of interactions = session total)
- Crash recovery and session resumption

---

## Example: VS Code Extension Implementation

```typescript
// VS Code extension adapter
class VSCodeImpactEstimatorExtension {
  private estimator: ImpactEstimator;
  private sessionId: string;
  
  async activate(context: vscode.ExtensionContext) {
    // Initialize core library
    this.estimator = new ImpactEstimator();
    await this.estimator.initialize({
      region: 'US-CA',
      outputDirectory: '.ai-impact/reports/',
      updateFrequencySeconds: 1
    });
    
    // Start session
    this.sessionId = this.estimator.startSession({
      projectName: vscode.workspace.name,
      projectPath: vscode.workspace.rootPath,
      gitBranch: await this.getGitBranch()
    });
    
    // Listen to language model API
    vscode.lm.onDidSendRequest(async (event) => {
      await this.estimator.captureInteraction(this.sessionId, {
        timestamp: new Date().toISOString(),
        type: 'chat',
        model: event.model.id,
        vendor: event.model.vendor,
        promptTokens: await event.model.countTokens(event.prompt),
        completionTokens: await event.model.countTokens(event.response),
        totalTokens: event.totalTokens,
        projectName: vscode.workspace.name
      });
    });
    
    // Display real-time metrics
    const statusBar = vscode.window.createStatusBarItem();
    this.estimator.subscribeToMetrics(this.sessionId, (metrics) => {
      statusBar.text = `💰 $${metrics.totalCostUsd.toFixed(2)} | ⚡ ${metrics.totalEnergyKwh.toFixed(2)} kWh | 🌍 ${metrics.totalCarbonKgCo2e.toFixed(2)} kg CO₂`;
      statusBar.show();
    });
    
    // End session on deactivate
    context.subscriptions.push({
      dispose: () => this.estimator.endSession(this.sessionId)
    });
  }
}
```

---

**Contract Version**: 1.0.0  
**Status**: Approved for implementation  
**Last Updated**: 2026-05-20
