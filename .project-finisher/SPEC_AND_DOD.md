# SPEC_AND_DOD — TradingOrg Project Finisher Run 1

## Project Baseline
- **Repository**: C:/Users/cblac/TradingOrg
- **Branch**: firm-on-upstream
- **Baseline commit**: f01a7af083ca037ee63265ceabc5bff39679db8f
- **Current mode**: REVERIFY
- **Objective**: Verify all Wave 0-1 features working, identify remaining gaps, prepare for Wave 2

## Acceptance Criteria (MUST satisfy)

### Core Functionality
1. **LLM Health**: Backend reachable via `/api/llm-health` with configured provider
2. **Model Resolution**: Deep and quick models selectable from dropdown
3. **Analysis Pipeline**: Can submit analysis via `/api/analyze` endpoint
4. **Run History**: Past runs retrievable via `/api/runs`
5. **Firm Dashboard**: Queue/screen buttons functional
6. **Paper Mode**: No live execution without 60 paper days

### Blocker Requirements (must resolve or document)
- BLK-001: Verify button behavior for cloud providers must be documented

## Definition of Done (Per Run)
- [ ] All PASS requirements independently verified
- [ ] All BLOCKED requirements have three-loop analysis completed
- [ ] STATE.json updated with current status
- [ ] EXECUTION-HISTORY.md appended with this run's findings
- [ ] Release status declared (READY-FOR-HUMAN-REVIEW / DEMO-ONLY / BLOCKED / FAILED)

## Risk Classification
- R0: Read-only API checks (`/api/health`, `/api/models`, `/api/runs`)
- R1: Browser UI interaction (clicking buttons, selecting models)
- R2: Submitting analysis job (`/api/analyze`)
- R3: Live trading execution (blocked by design until paper_days >= 60)

## Stopping Conditions
- Safety gate: Any R3 operation attempted without authorization
- Authorization gate: Live trade submission without explicit approval
- Dependency gate: LLM backend unreachable after three retries

## Demo/Live Limitations
- **Demo mode**: All analysis runs use Groq free tier
- **Live mode**: Blocked by `can_execute.allowed = false` (needs 60 paper days)
- **Data**: Paper trading only, no real money involved
