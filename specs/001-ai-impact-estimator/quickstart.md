# Quickstart Guide: AI Impact Estimator

**Feature**: AI Impact Estimator for Software Development  
**Date**: 2026-05-20

Get started with the AI Impact Estimator in under 5 minutes.

---

## What is AI Impact Estimator?

A lightweight tool that automatically tracks and reports the real-world impact of using AI assistance during software development. It measures:

- 💰 **Financial cost** (tokens and dollars)
- ⚡ **Energy consumption** (kWh)
- 🌍 **Carbon emissions** (kg CO₂e)
- 💧 **Water consumption** (liters)

**Key Features**:
- ✅ Zero workflow changes - completely passive tracking
- ✅ Real-time impact display while you code
- ✅ Comprehensive session reports at end of work
- ✅ Phase-aware attribution (spec → test → implement → refactor)
- ✅ Lightweight: <1% CPU, <50MB memory

---

## Installation

### Prerequisites
- VS Code 1.85 or later
- Active AI assistant (GitHub Copilot, OpenAI, Claude, etc.)

### Install from VS Code Marketplace

1. Open VS Code
2. Go to Extensions (Ctrl/Cmd + Shift + X)
3. Search for "AI Impact Estimator"
4. Click **Install**
5. Reload VS Code when prompted

### Install from Source (Development)

```bash
# Clone repository
git clone https://github.com/your-org/ai-impact-estimator.git
cd ai-impact-estimator

# Install dependencies
npm install

# Build extension
npm run build

# Install locally
code --install-extension ./ai-impact-estimator-1.0.0.vsix
```

---

## First Run

### Step 1: Open a Project

Open any workspace or folder in VS Code. The AI Impact Estimator will automatically start a session on your first AI interaction.

### Step 2: Use AI Assistance

Use your AI assistant as normal:
- Accept code completions
- Chat with AI about code
- Generate code with inline suggestions
- Refactor with AI help

**No manual logging required!** The tool captures everything automatically.

### Step 3: View Real-Time Impact

Look at the VS Code status bar (bottom right):

```
💰 $2.45 | ⚡ 0.5 kWh | 🌍 0.2 kg CO₂
```

Click the status bar item for detailed breakdown:
- Total interactions
- Tokens used
- Energy consumed
- Carbon emitted
- Water used

### Step 4: Get Session Report

When you close VS Code or end your session, a comprehensive report is automatically generated:

**Location**: `.ai-impact/reports/session-{date}.md`

Open the report to see:
- Total impact across all dimensions
- Breakdown by development phase
- Contextual comparisons (e.g., "Equivalent to driving 3.1 miles")
- Insights and recommendations

---

## Quick Configuration

### Set Your Region (Optional)

The tool uses your region to calculate carbon emissions based on local grid intensity.

1. Open Settings (Ctrl/Cmd + ,)
2. Search for "AI Impact Estimator"
3. Set **Region** to your location (e.g., `US-CA`, `EU-FR`, `CN`)

Or edit `.ai-impact/config.json`:

```json
{
  "user_preferences": {
    "region": "US-CA"
  }
}
```

### Customize Reports (Optional)

```json
{
  "report_preferences": {
    "output_format": "markdown",
    "output_directory": ".ai-impact/reports/",
    "include_contextual_comparisons": true,
    "auto_generate_on_session_end": true
  }
}
```

---

## Common Use Cases

### Use Case 1: Track a Feature Development Session

**Goal**: Understand AI impact for building a specific feature

**Steps**:
1. Create feature branch: `git checkout -b feature/new-widget`
2. Work on feature with AI assistance
3. When done, end session or close IDE
4. Review report in `.ai-impact/reports/`

**Report will show**:
- Total cost of building this feature
- Which phase (spec/test/implement) used most AI
- Recommendations for optimization

---

### Use Case 2: Compare Different AI Models

**Goal**: See if using GPT-4 vs GPT-3.5 affects cost

**Steps**:
1. Work with GPT-4 for first part of session
2. Switch to GPT-3.5 for comparison
3. Check session report "Models Used" section

**Report will show**:
- Cost per model
- Interactions per model
- Average tokens per model

---

### Use Case 3: Team Impact Awareness

**Goal**: Share session reports with team

**Steps**:
1. Commit `.ai-impact/reports/` directory to git (optional)
2. Team members review each other's reports
3. Discuss patterns and optimization strategies
4. Set team guidelines based on findings

**Benefits**:
- Visibility into team-wide AI usage
- Identify opportunities for cost savings
- Share best practices

---

### Use Case 4: Historical Estimation

**Goal**: Estimate AI usage for an existing codebase

**Steps**:
1. Clone repository: `git clone <repo-url>`
2. Run estimation tool: `ai-impact-estimator estimate`
3. Review estimation report

**Report will show**:
- Estimated total impact (with confidence intervals)
- Likely AI-assisted commits
- Patterns suggesting AI usage
- Recommendations for future tracking

---

## Understanding the Reports

### Key Metrics Explained

**💰 Cost (USD)**
- How much you paid for AI API calls
- Based on token counts and model pricing
- Includes both input (prompt) and output (completion) tokens

**⚡ Energy (kWh)**
- Electricity consumed by AI model inference
- Includes both computation and datacenter overhead (PUE)
- Accounts for cooling, lighting, and other infrastructure

**🌍 Carbon (kg CO₂e)**
- Carbon emissions from electricity generation
- Based on your regional grid carbon intensity
- Lower in regions with clean energy (hydro, solar, wind)

**💧 Water (liters)**
- Water consumed for datacenter cooling
- Includes direct (cooling) and indirect (power generation) usage
- Varies by datacenter cooling method and location

### Contextual Comparisons

Reports include everyday comparisons to make numbers intuitive:

- **$12.45 cost** = "2.5 cups of coffee"
- **2.8 kWh energy** = "Powering a laptop for 9.3 hours"
- **1.2 kg CO₂** = "Driving 3.1 miles"
- **5.6 L water** = "3 toilet flushes"

### Development Phases

The tool detects which phase you're in:

- **Specification**: Writing specs, design docs, planning
- **Test Writing**: Creating tests (TDD red phase)
- **Implementation**: Making tests pass (TDD green phase)
- **Debugging**: Fixing failing tests or bugs
- **Refactoring**: Improving code structure (TDD refactor phase)

Phase attribution helps answer:
- "Do I use more AI during planning or coding?"
- "Is debugging consuming excessive AI resources?"
- "How much does AI help with refactoring?"

---

## Best Practices

### ✅ Do

1. **Review reports regularly**: Learn your AI usage patterns
2. **Set region correctly**: For accurate carbon calculations
3. **Share reports with team**: Build collective awareness
4. **Use insights**: Apply recommendations to optimize usage
5. **Trust the tool**: Let it work passively, no manual logging needed

### ❌ Don't

1. **Don't obsess over exact numbers**: Estimates have uncertainty, focus on trends
2. **Don't disable tracking**: It has negligible performance impact (<1% CPU)
3. **Don't ignore recommendations**: Reports provide actionable insights
4. **Don't compare sessions out of context**: Different tasks have different AI needs
5. **Don't worry about minor interactions**: Small code completions are efficient

---

## Troubleshooting

### Problem: Status bar not showing

**Solution**: Check that extension is enabled:
1. Open Extensions panel
2. Search "AI Impact Estimator"
3. Ensure it shows "Enabled"
4. Reload VS Code if just installed

### Problem: Reports not generating

**Solution**: Check configuration:
1. Verify `.ai-impact/` directory exists in project root
2. Check `auto_generate_on_session_end` is `true` in config
3. Try manual command: Ctrl/Cmd + Shift + P → "AI Impact: Generate Report"

### Problem: Inaccurate token counts

**Solution**: 
1. Ensure you're using supported AI providers (Copilot, OpenAI, Claude)
2. Check extension logs: Developer → Show Logs → AI Impact Estimator
3. Report issue with model identifier for profile update

### Problem: High memory usage

**Solution**:
1. Check session duration (>12 hours can accumulate data)
2. Manually end session: Command Palette → "AI Impact: End Session"
3. Adjust `max_in_memory_interactions` in config (default: 500)

---

## Command Reference

Access via Command Palette (Ctrl/Cmd + Shift + P):

| Command | Description |
|---------|-------------|
| `AI Impact: Start New Session` | Manually start a new session |
| `AI Impact: End Session` | End current session and generate report |
| `AI Impact: Generate Report` | Generate report for current session |
| `AI Impact: Show Metrics` | Open detailed metrics panel |
| `AI Impact: Estimate Repository` | Run historical estimation on current repo |
| `AI Impact: Refresh Model Profiles` | Update AI model resource profiles |
| `AI Impact: Open Config` | Open configuration file |
| `AI Impact: View Last Report` | Open most recent session report |

---

## Advanced Configuration

### Full Configuration Example

```json
{
  "version": "1.0.0",
  "user_preferences": {
    "region": "US-CA",
    "carbon_intensity_override_g_per_kwh": null,
    "datacenter_pue_override": null,
    "water_per_kwh_override": null
  },
  "report_preferences": {
    "output_format": "markdown",
    "output_directory": ".ai-impact/reports/",
    "include_contextual_comparisons": true,
    "include_raw_data": false,
    "auto_generate_on_session_end": true
  },
  "impact_thresholds": {
    "max_cost_per_session_usd": 50.0,
    "max_carbon_per_session_kg": 5.0,
    "max_interactions_per_session": 1000
  },
  "notification_preferences": {
    "show_real_time_display": true,
    "notify_on_threshold_exceeded": true,
    "update_frequency_seconds": 1
  },
  "privacy": {
    "collect_telemetry": false,
    "anonymize_project_names": false
  }
}
```

### Custom Model Profiles

Add profiles for custom or local models:

```json
{
  "custom_model_profiles": [
    {
      "model_id": "my-custom-llm",
      "vendor": "local",
      "model_family": "custom",
      "version": "1.0",
      "pricing": {
        "input_cost_per_1m_tokens": 0.0,
        "output_cost_per_1m_tokens": 0.0,
        "currency": "USD",
        "effective_date": "2026-05-20"
      },
      "energy_profile": {
        "kwh_per_1k_tokens_estimate": 0.0005,
        "confidence": "medium"
      },
      "datacenter_metrics": {
        "pue": 1.0,
        "water_per_kwh": 0.0
      },
      "metadata": {
        "max_context_tokens": 4096,
        "last_updated": "2026-05-20"
      }
    }
  ]
}
```

---

## Next Steps

1. **Use AI as normal** - Let the tool track passively
2. **Review your first report** - Understand your baseline
3. **Experiment with settings** - Customize to your needs
4. **Share with team** - Build collective awareness
5. **Optimize usage** - Apply insights from reports

---

## Getting Help

- **Documentation**: [Full docs](../plan.md)
- **Issues**: [GitHub Issues](https://github.com/your-org/ai-impact-estimator/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-org/ai-impact-estimator/discussions)
- **Email**: support@ai-impact-estimator.dev

---

**Happy tracking! 🚀**

_Build awesome software while understanding your AI footprint._
