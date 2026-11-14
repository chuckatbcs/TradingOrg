#!/usr/bin/env python3
"""Generate pipeline visualization pages — Impeccable Edition."""

import json
from pathlib import Path

_ROOT = Path(__file__).resolve().parent
_STATIC = _ROOT / "webapp" / "static"

# ============================================================================
# MAIN PIPELINE PAGE — Impeccable Edition
# ============================================================================
main_html = r'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Trading Pipeline — Autonomous Trade Flow</title>
    <meta name="description" content="Visualize and control the 7-stage autonomous trading workflow from discovery through planning.">
    <style>
        :root {
            --bg: #080c12;
            --bg-elevated: #0e141c;
            --panel: #121a24;
            --panel-hover: #162030;
            --border: #1e2a3a;
            --border-bright: #2a3d52;
            --text: #ecf0f4;
            --text-muted: #8899aa;
            --text-dim: #708898;
            --accent: #3b82f6;
            --accent-strong: #2563eb;
            --accent-dim: #1e40af;
            --accent-glow: rgba(59, 130, 246, 0.4);
            --accent-subtle: rgba(59, 130, 246, 0.08);
            --green: #22c55e;
            --green-dim: #16a34a;
            --green-glow: rgba(34, 197, 94, 0.35);
            --green-subtle: rgba(34, 197, 94, 0.08);
            --red: #ef4444;
            --red-dim: #dc2626;
            --red-glow: rgba(239, 68, 68, 0.35);
            --red-subtle: rgba(239, 68, 68, 0.08);
            --yellow: #f59e0b;
            --yellow-dim: #d97706;
            --yellow-glow: rgba(245, 158, 11, 0.35);
            --yellow-subtle: rgba(245, 158, 11, 0.08);
            --purple: #a855f7;
            --purple-glow: rgba(168, 85, 247, 0.35);
            --purple-subtle: rgba(168, 85, 247, 0.08);
            --radius-sm: 8px;
            --radius-md: 12px;
            --radius-lg: 18px;
            --radius-xl: 24px;
            --shadow-xs: 0 1px 2px rgba(0,0,0,0.3);
            --shadow-sm: 0 2px 8px rgba(0,0,0,0.3);
            --shadow-md: 0 8px 24px rgba(0,0,0,0.35);
            --shadow-lg: 0 16px 48px rgba(0,0,0,0.4);
            --shadow-xl: 0 24px 64px rgba(0,0,0,0.5);
            --transition-fast: 120ms ease-out;
            --transition: 200ms ease-out;
            --transition-slow: 350ms ease-out;
            --font-mono: 'JetBrains Mono', 'Fira Code', 'SF Mono', Menlo, monospace;
            --font-ui: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            --font-display: 'Space Grotesk', var(--font-ui);
            --container-max: 1400px;
            --header-h: 72px;
            --focus-ring: 0 0 0 3px var(--accent-glow);
        }

        @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&display=swap');

        *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

        html { scroll-behavior: smooth; }
        @media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } }

        body {
            background: var(--bg);
            background-color: #06090e;
            color: var(--text);
            font-family: var(--font-ui);
            line-height: 1.65;
            min-height: 100vh;
            -webkit-font-smoothing: antialiased;
            -moz-osx-font-smoothing: grayscale;
        }

        /* Atmospheric background layers */
        body::before {
            content: '';
            position: fixed; inset: 0;
            background:
                radial-gradient(ellipse 90% 60% at 40% -10%, var(--accent-subtle), transparent 60%),
                radial-gradient(ellipse 70% 50% at 110% 110%, var(--purple-subtle), transparent 60%),
                radial-gradient(ellipse 50% 40% at -10% 50%, var(--green-subtle), transparent 50%),
                linear-gradient(180deg, var(--bg) 0%, #0a1018 100%);
            pointer-events: none; z-index: -2;
        }

        body::after {
            content: '';
            position: fixed; inset: 0;
            background-image:
                linear-gradient(rgba(59,130,246,0.015) 1px, transparent 1px),
                linear-gradient(90deg, rgba(59,130,246,0.015) 1px, transparent 1px);
            background-size: 80px 80px;
            pointer-events: none; z-index: -1;
            mask-image: radial-gradient(ellipse at center, black 30%, transparent 80%);
        }

        /* Scrollbar styling */
        ::-webkit-scrollbar { width: 8px; height: 8px; }
        ::-webkit-scrollbar-track { background: var(--bg); }
        ::-webkit-scrollbar-thumb { background: var(--border-bright); border-radius: 4px; border: 2px solid var(--bg); }
        ::-webkit-scrollbar-thumb:hover { background: var(--accent); }
        ::-webkit-scrollbar-corner { background: var(--bg); }

        /* Selection */
        ::selection { background: var(--accent-subtle); color: var(--text); }

        /* Focus visible */
        :focus-visible { outline: none; box-shadow: var(--focus-ring); border-radius: var(--radius-sm); }

        /* Header */
        .header {
            position: sticky; top: 0; z-index: 100;
            height: var(--header-h);
            background: linear-gradient(180deg, rgba(8,12,18,0.98) 0%, rgba(8,12,18,0.85) 100%);
            backdrop-filter: blur(20px) saturate(180%);
            border-bottom: 1px solid var(--border);
        }

        .header-inner {
            max-width: var(--container-max); margin: 0 auto; height: 100%;
            display: flex; align-items: center; justify-content: space-between; gap: 24px;
            padding: 0 24px;
        }

        .brand {
            display: flex; align-items: center; gap: 14px;
            text-decoration: none; color: var(--text);
            padding: 8px 12px 8px 8px; border-radius: var(--radius-md);
            transition: var(--transition-fast);
        }
        .brand:hover { background: var(--accent-subtle); }

        .brand-mark {
            width: 44px; height: 44px; border-radius: var(--radius-sm);
            background: linear-gradient(135deg, var(--accent) 0%, var(--purple) 100%);
            display: flex; align-items: center; justify-content: center;
            font-family: var(--font-display); font-weight: 700; font-size: 1.2rem;
            letter-spacing: -0.03em; color: white;
            box-shadow:
                var(--shadow-md),
                0 0 0 1px rgba(255,255,255,0.05),
                0 0 24px var(--accent-glow);
            position: relative; overflow: hidden;
        }
        .brand-mark::before {
            content: ''; position: absolute; inset: 0;
            background: linear-gradient(135deg, rgba(255,255,255,0.2) 0%, transparent 50%);
            opacity: 0; transition: var(--transition);
        }
        .brand:hover .brand-mark::before { opacity: 1; }

        .brand-text { display: flex; flex-direction: column; line-height: 1.15; }
        .brand-title {
            font-family: var(--font-display); font-size: 1.1rem; font-weight: 600;
            letter-spacing: -0.02em; background: linear-gradient(90deg, var(--text) 0%, var(--text-muted) 100%);
            -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
        }
        .brand-subtitle {
            font-size: 0.6rem; color: var(--text-dim); text-transform: uppercase;
            letter-spacing: 0.12em; font-weight: 500;
        }

        .nav { display: flex; align-items: center; gap: 6px; }
        .nav-link {
            padding: 10px 18px; border-radius: var(--radius-md);
            font-size: 0.82rem; font-weight: 500; color: var(--text-muted);
            text-decoration: none; transition: var(--transition-fast);
            border: 1px solid transparent; position: relative;
        }
        .nav-link::after {
            content: ''; position: absolute; bottom: 8px; left: 50%; width: 0; height: 2px;
            background: var(--accent); border-radius: 1px; transition: var(--transition);
            transform: translateX(-50%);
        }
        .nav-link:hover { color: var(--text); background: var(--panel); border-color: var(--border); }
        .nav-link:hover::after { width: 60%; }
        .nav-link.active { color: var(--accent); background: var(--accent-subtle); border-color: rgba(59,130,246,0.2); }
        .nav-link.active::after { width: 60%; }

        .header-actions { display: flex; align-items: center; gap: 14px; }

        .status-indicator {
            display: flex; align-items: center; gap: 10px;
            padding: 8px 16px; background: var(--panel); border: 1px solid var(--border);
            border-radius: var(--radius-md); font-size: 0.72rem; font-weight: 600;
            text-transform: uppercase; letter-spacing: 0.06em; transition: var(--transition-fast);
        }
        .status-indicator:hover { border-color: var(--border-bright); }

        .status-dot {
            width: 10px; height: 10px; border-radius: 50%;
            box-shadow: 0 0 12px currentColor;
            animation: pulse 2.5s ease-in-out infinite;
        }
        .status-dot.warning { color: var(--yellow); box-shadow: 0 0 12px var(--yellow-glow); }
        .status-dot.error { color: var(--red); box-shadow: 0 0 12px var(--red-glow); }
        .status-dot.running { color: var(--accent); box-shadow: 0 0 12px var(--accent-glow); animation: pulse-running 1.5s ease-in-out infinite; }

        @keyframes pulse { 0%,100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.6; transform: scale(0.9); } }
        @keyframes pulse-running { 0%,100% { opacity: 1; } 50% { opacity: 0.4; } }

        /* Main content */
        .main { max-width: var(--container-max); margin: 0 auto; padding: 40px 24px 80px; }

        .page-header { margin-bottom: 48px; }
        .page-title {
            font-family: var(--font-display); font-size: clamp(2rem, 4vw, 2.75rem);
            font-weight: 700; letter-spacing: -0.03em; margin-bottom: 12px;
            background: linear-gradient(90deg, var(--text) 0%, var(--accent) 50%, var(--purple) 100%);
            -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
            background-size: 200% 100%; animation: gradient-shift 4s ease-in-out infinite;
        }
        @keyframes gradient-shift { 0%,100% { background-position: 0% 50%; } 50% { background-position: 100% 50%; } }

        .page-subtitle {
            color: var(--text-muted); font-size: 1.05rem; max-width: 64ch;
            font-weight: 400; line-height: 1.7;
        }

        /* Summary Bar */
        .summary-bar {
            display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 40px;
        }
        @media (max-width: 1000px) { .summary-bar { grid-template-columns: repeat(2, 1fr); } }
        @media (max-width: 600px) { .summary-bar { grid-template-columns: 1fr; } }

        .summary-card {
            background: linear-gradient(180deg, var(--panel) 0%, var(--bg-elevated) 100%);
            border: 1px solid var(--border); border-radius: var(--radius-lg); padding: 24px;
            display: flex; flex-direction: column; gap: 10px; transition: var(--transition);
            position: relative; overflow: hidden;
        }
        .summary-card::before {
            content: ''; position: absolute; top: 0; left: 0; right: 0; height: 3px;
            background: var(--accent); opacity: 0; transition: var(--transition);
        }
        .summary-card:hover {
            border-color: var(--border-bright); transform: translateY(-3px);
            box-shadow: var(--shadow-lg);
        }
        .summary-card:hover::before { opacity: 1; }
        .summary-card.warning::before { background: var(--yellow); }
        .summary-card.blocked::before { background: var(--red); }
        .summary-card.success::before { background: var(--green); }
        .summary-card.running::before { background: var(--accent); opacity: 1; animation: bar-pulse 2s ease-in-out infinite; }
        @keyframes bar-pulse { 0%,100% { opacity: 1; } 50% { opacity: 0.5; } }

        .summary-label { font-size: 0.62rem; color: var(--text-dim); text-transform: uppercase; letter-spacing: 0.12em; font-weight: 600; }
        .summary-value { font-size: 2rem; font-weight: 700; font-family: var(--font-mono); color: var(--text); line-height: 1.1; }
        .summary-detail { font-size: 0.8rem; color: var(--text-muted); display: flex; align-items: center; gap: 6px; }
        .summary-detail .dot { width: 6px; height: 6px; border-radius: 50%; background: currentColor; }

        /* Pipeline Flow */
        .pipeline-flow { display: flex; flex-direction: column; gap: 18px; }

        .pipeline-stage { position: relative; }

        /* Connector line between stages */
        .pipeline-stage:not(:last-child)::after {
            content: ''; position: absolute; left: 66px; top: 108px; bottom: -18px; width: 2px;
            background: linear-gradient(180deg, var(--border) 0%, var(--accent) 20%, var(--accent) 80%, var(--border) 100%);
            z-index: 0; opacity: 0.6;
        }
        .pipeline-stage:not(:last-child).has-running::after {
            background: linear-gradient(180deg, var(--accent) 0%, var(--accent) 100%); opacity: 1;
            animation: flow-down 2s linear infinite;
        }
        @keyframes flow-down { 0% { background-position: 0% 0%; } 100% { background-position: 0% 200%; } }

        .stage-card {
            position: relative; z-index: 1;
            display: grid; grid-template-columns: 88px 1fr 300px; gap: 24px;
            background: linear-gradient(180deg, var(--panel) 0%, var(--bg-elevated) 100%);
            border: 1px solid var(--border); border-radius: var(--radius-xl); padding: 24px;
            transition: var(--transition); text-decoration: none; color: inherit;
            cursor: pointer;
        }
        .stage-card:hover {
            border-color: var(--accent); box-shadow: var(--shadow-xl), 0 0 32px var(--accent-glow);
            transform: translateX(6px);
        }
        .stage-card:focus-visible { outline: none; box-shadow: var(--focus-ring), var(--shadow-xl); }

        .stage-card.blocked { border-color: rgba(239,68,68,0.4); }
        .stage-card.blocked:hover { box-shadow: var(--shadow-xl), 0 0 32px var(--red-glow); }
        .stage-card.warning { border-color: rgba(245,158,11,0.4); }
        .stage-card.warning:hover { box-shadow: var(--shadow-xl), 0 0 32px var(--yellow-glow); }
        .stage-card.success { border-color: rgba(34,197,94,0.4); }
        .stage-card.success:hover { box-shadow: var(--shadow-xl), 0 0 32px var(--green-glow); }
        .stage-card.running { border-color: rgba(59,130,246,0.5); }
        .stage-card.running:hover { box-shadow: var(--shadow-xl), 0 0 32px var(--accent-glow); }

        .stage-icon {
            display: flex; align-items: center; justify-content: center;
            width: 64px; height: 64px; border-radius: var(--radius-md);
            background: linear-gradient(135deg, var(--accent) 0%, var(--purple) 100%);
            flex-shrink: 0; margin-top: 4px; position: relative; overflow: hidden;
        }
        .stage-icon::before {
            content: ''; position: absolute; inset: 0;
            background: linear-gradient(135deg, rgba(255,255,255,0.15) 0%, transparent 50%);
        }
        .stage-icon svg { width: 30px; height: 30px; color: white; z-index: 1; }
        .stage-icon.warning { background: linear-gradient(135deg, var(--yellow) 0%, #fbbf24 100%); }
        .stage-icon.error { background: linear-gradient(135deg, var(--red) 0%, #fb7185 100%); }
        .stage-icon.success { background: linear-gradient(135deg, var(--green) 0%, #4ade80 100%); }
        .stage-icon.pending { background: linear-gradient(135deg, var(--text-muted) 0%, var(--text-dim) 100%); }
        .stage-icon.running { background: linear-gradient(135deg, var(--accent) 0%, var(--accent-strong) 100%); animation: icon-pulse 2s ease-in-out infinite; }
        @keyframes icon-pulse { 0%,100% { box-shadow: 0 0 20px var(--accent-glow); } 50% { box-shadow: 0 0 32px var(--accent-glow), 0 0 48px var(--accent-glow); } }

        .stage-content { display: flex; flex-direction: column; justify-content: center; gap: 10px; min-width: 0; }
        .stage-header { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
        .stage-name { font-family: var(--font-display); font-size: 1.2rem; font-weight: 600; letter-spacing: -0.02em; }
        .stage-badge {
            display: inline-flex; align-items: center; gap: 6px;
            padding: 4px 12px; border-radius: 100px;
            font-size: 0.6rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.08em;
            border: 1px solid; transition: var(--transition-fast);
        }
        .stage-badge.active { background: var(--accent-subtle); color: var(--accent); border-color: var(--accent); }
        .stage-badge.blocked { background: var(--red-subtle); color: var(--red); border-color: var(--red); }
        .stage-badge.warning { background: var(--yellow-subtle); color: var(--yellow); border-color: var(--yellow); }
        .stage-badge.success { background: var(--green-subtle); color: var(--green); border-color: var(--green); }
        .stage-badge.pending { background: rgba(90,106,122,0.15); color: var(--text-muted); border-color: var(--text-muted); }
        .stage-badge.running { background: var(--accent-subtle); color: var(--accent); border-color: var(--accent); animation: badge-pulse 1.5s ease-in-out infinite; }
        @keyframes badge-pulse { 0%,100% { opacity: 1; } 50% { opacity: 0.7; } }

        .stage-desc { font-size: 0.875rem; color: var(--text-muted); line-height: 1.6; max-width: 100%; }
        .stage-metrics { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 4px; }
        .metric {
            display: inline-flex; align-items: center; gap: 8px;
            padding: 6px 12px; background: var(--bg); border: 1px solid var(--border);
            border-radius: var(--radius-sm); font-size: 0.68rem; font-family: var(--font-mono);
            color: var(--text-muted); transition: var(--transition-fast);
        }
        .metric:hover { border-color: var(--border-bright); color: var(--text); }
        .metric strong { color: var(--text); font-weight: 600; }

        .stage-actions {
            display: flex; flex-direction: column; align-items: flex-end; justify-content: center;
            gap: 12px; padding-left: 20px; border-left: 1px solid var(--border);
        }
        .stage-status { display: flex; flex-direction: column; align-items: flex-end; gap: 4px; }
        .status-label { font-size: 0.58rem; color: var(--text-dim); text-transform: uppercase; letter-spacing: 0.1em; font-weight: 600; }
        .status-value { font-size: 0.875rem; font-weight: 600; font-family: var(--font-mono); }
        .status-value.running { color: var(--accent); }
        .status-value.blocked { color: var(--red); }
        .status-value.warning { color: var(--yellow); }
        .status-value.success { color: var(--green); }
        .status-value.idle { color: var(--text-muted); }

        .stage-btn {
            display: inline-flex; align-items: center; justify-content: center; gap: 8px;
            padding: 12px 22px; background: transparent; border: 1px solid var(--border);
            border-radius: var(--radius-md); font-size: 0.82rem; font-weight: 600;
            color: var(--text-muted); cursor: pointer; transition: var(--transition-fast);
            white-space: nowrap; font-family: var(--font-ui);
        }
        .stage-btn:hover {
            background: var(--accent); border-color: var(--accent); color: white;
            box-shadow: 0 4px 16px var(--accent-glow); transform: translateY(-1px);
        }
        .stage-btn:active { transform: translateY(0); }
        .stage-btn:disabled { opacity: 0.4; cursor: not-allowed; transform: none; }
        .stage-btn.primary {
            background: linear-gradient(135deg, var(--accent) 0%, var(--accent-strong) 100%);
            border-color: transparent; color: white;
            box-shadow: 0 4px 16px var(--accent-glow);
        }
        .stage-btn.primary:hover { transform: translateY(-2px); box-shadow: 0 8px 24px var(--accent-glow); }

        .stage-arrow {
            display: flex; align-items: center; justify-content: center;
            width: 40px; height: 40px; border-radius: 50%;
            background: var(--bg); border: 1px solid var(--border);
            color: var(--text-dim); transition: var(--transition-fast);
        }
        .stage-card:hover .stage-arrow {
            background: var(--accent); border-color: var(--accent); color: white;
            box-shadow: 0 0 16px var(--accent-glow); transform: translateX(4px);
        }

        /* Alerts Panel */
        .alerts-panel { margin-top: 48px; display: grid; grid-template-columns: repeat(auto-fit, minmax(380px, 1fr)); gap: 20px; }
        @media (max-width: 800px) { .alerts-panel { grid-template-columns: 1fr; } }

        .alert-card {
            background: linear-gradient(180deg, var(--panel) 0%, var(--bg-elevated) 100%);
            border: 1px solid var(--border); border-radius: var(--radius-xl); padding: 24px;
            display: flex; flex-direction: column; gap: 16px; transition: var(--transition);
        }
        .alert-card:hover { border-color: var(--border-bright); }
        .alert-card.blockers { border-color: rgba(239,68,68,0.3); }
        .alert-card.decisions { border-color: rgba(245,158,11,0.3); }

        .alert-header { display: flex; align-items: center; gap: 12px; }
        .alert-icon {
            width: 40px; height: 40px; border-radius: var(--radius-sm);
            display: flex; align-items: center; justify-content: center; flex-shrink: 0;
        }
        .alert-card.blockers .alert-icon { background: var(--red-subtle); color: var(--red); }
        .alert-card.decisions .alert-icon { background: var(--yellow-subtle); color: var(--yellow); }
        .alert-icon svg { width: 20px; height: 20px; }
        .alert-title { font-family: var(--font-display); font-size: 0.95rem; font-weight: 600; }
        .alert-count { font-size: 0.75rem; font-family: var(--font-mono); color: var(--text-dim); background: var(--bg); padding: 2px 8px; border-radius: var(--radius-sm); border: 1px solid var(--border); }

        .alert-list { display: flex; flex-direction: column; gap: 10px; }
        .alert-item {
            display: flex; align-items: flex-start; gap: 12px;
            padding: 14px; background: var(--bg); border: 1px solid var(--border);
            border-radius: var(--radius-md); font-size: 0.82rem; line-height: 1.6;
            transition: var(--transition-fast);
        }
        .alert-item:hover { border-color: var(--border-bright); }
        .alert-item .alert-dot { width: 10px; height: 10px; border-radius: 50%; margin-top: 3px; flex-shrink: 0; }
        .alert-card.blockers .alert-dot { background: var(--red); box-shadow: 0 0 10px var(--red-glow); }
        .alert-card.decisions .alert-dot { background: var(--yellow); box-shadow: 0 0 10px var(--yellow-glow); }
        .alert-item strong { color: var(--text); }
        .alert-item code { font-family: var(--font-mono); font-size: 0.7rem; background: var(--bg-elevated); padding: 2px 8px; border-radius: 4px; color: var(--accent); border: 1px solid var(--border); }

        /* Responsive */
        @media (max-width: 1150px) {
            .stage-card { grid-template-columns: 72px 1fr; grid-template-rows: auto auto 1fr; }
            .stage-icon { grid-row: 1 / 3; margin-top: 0; }
            .stage-actions { grid-column: 2; flex-direction: row; justify-content: space-between; align-items: center; padding-left: 0; border-left: none; border-top: 1px solid var(--border); padding-top: 16px; margin-top: 8px; }
            .stage-status { align-items: flex-start; }
            .stage-btn { padding: 10px 18px; font-size: 0.78rem; }
        }
        @media (max-width: 760px) {
            .header-inner { flex-wrap: wrap; gap: 16px; height: auto; padding: 16px; }
            .nav { order: 3; width: 100%; justify-content: center; }
            .brand-text { display: none; }
            .brand-mark { width: 48px; height: 48px; font-size: 1.3rem; }
            .stage-card { grid-template-columns: 1fr; text-align: center; }
            .stage-icon { margin: 0 auto; grid-row: 1; }
            .stage-header { justify-content: center; }
            .stage-metrics { justify-content: center; }
            .stage-actions { justify-content: center; flex-wrap: wrap; }
            .stage-status { align-items: center; }
            .stage-btn { width: 100%; max-width: 280px; }
            .pipeline-stage:not(:last-child)::after { left: 50%; top: auto; bottom: -18px; width: 2px; height: 18px; }
        }

        @media (prefers-reduced-motion: reduce) {
            *, *::before, *::after { animation-duration: 0.01ms !important; transition-duration: 0.01ms !important; }
        }

        /* Toast notifications */
        .toast-container { position: fixed; bottom: 24px; right: 24px; z-index: 1000; display: flex; flex-direction: column; gap: 10px; pointer-events: none; }
        .toast {
            pointer-events: auto; display: flex; align-items: center; gap: 12px;
            padding: 14px 20px; background: var(--panel); border: 1px solid var(--border);
            border-radius: var(--radius-md); font-size: 0.82rem; font-weight: 500;
            box-shadow: var(--shadow-lg); animation: toast-in 0.35s ease-out;
            max-width: 360px; border-left: 3px solid var(--accent);
        }
        .toast.success { border-left-color: var(--green); }
        .toast.error { border-left-color: var(--red); }
        .toast.warning { border-left-color: var(--yellow); }
        .toast .toast-icon { width: 20px; height: 20px; flex-shrink: 0; }
        .toast.success .toast-icon { color: var(--green); }
        .toast.error .toast-icon { color: var(--red); }
        .toast.warning .toast-icon { color: var(--yellow); }
        @keyframes toast-in { from { opacity: 0; transform: translateX(100px); } to { opacity: 1; transform: translateX(0); } }
        @keyframes toast-out { from { opacity: 1; transform: translateX(0); } to { opacity: 0; transform: translateX(100px); } }

        /* Live indicator pulse */
        .live-indicator { display: inline-flex; align-items: center; gap: 6px; font-size: 0.65rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.08em; color: var(--green); }
        .live-indicator::before { content: ''; width: 8px; height: 8px; border-radius: 50%; background: var(--green); box-shadow: 0 0 8px var(--green-glow); animation: live-pulse 1.5s ease-in-out infinite; }
        @keyframes live-pulse { 0%,100% { opacity: 1; } 50% { opacity: 0.4; } }
        .skip-link { position: absolute; left: -9999px; top: 8px; z-index: 9999; background: var(--accent); color: #fff; padding: 8px 14px; border-radius: var(--radius-sm); font-weight: 600; text-decoration: none; }
        .skip-link:focus { left: 16px; outline: none; box-shadow: var(--focus-ring); }
        input, select, textarea { color-scheme: dark; }
    </style>
</head>
<body>
    <a href="#main-content" class="skip-link">Skip to main content</a>
    <header class="header" role="banner">
        <div class="header-inner">
            <a href="/pipeline" class="brand" aria-label="Trading Pipeline Home">
                <div class="brand-mark">TA</div>
                <div class="brand-text">
                    <span class="brand-title">TradingAgents</span>
                    <span class="brand-subtitle">Autonomous Trading Firm</span>
                </div>
            </a>
            <nav class="nav" aria-label="Main navigation">
                <a href="/" class="nav-link">Research</a>
                <a href="/firm" class="nav-link">Firm Dashboard</a>
                <a href="/pipeline" class="nav-link active" aria-current="page">Pipeline</a>
                <a href="/docs/MODELS.md" class="nav-link">Docs</a>
            </nav>
            <div class="header-actions">
                <div class="status-indicator" id="systemStatus" role="status" aria-live="polite">
                    <span class="status-dot" id="statusDot"></span>
                    <span id="statusText">System Idle</span>
                </div>
            </div>
        </div>
    </header>

    <main id="main-content" class="main" role="main">
        <div class="page-header">
            <h1 class="page-title">Autonomous Trade Pipeline</h1>
            <p class="page-subtitle">Visualize and control the 7-stage workflow from discovery through planning. Each stage links to detailed settings, live outputs, and execution controls.</p>
        </div>

        <div class="summary-bar" id="summaryBar" role="region" aria-label="Pipeline summary"></div>

        <div class="pipeline-flow" id="pipelineFlow" role="list" aria-label="Pipeline stages"></div>

        <section class="alerts-panel" id="alertsPanel" aria-label="Blockers and Decision Points"></section>
    </main>

    <div class="toast-container" id="toastContainer" aria-live="polite" aria-atomic="true"></div>

    <script>
        const modules = [
            {
                id: 'discovery',
                name: 'Discovery',
                icon: 'search',
                desc: 'Technical screening (RSI, ADX, volume ratio) across watchlist or market universe to surface top candidates for analysis.',
                route: '/pipeline/discovery',
                status: 'idle',
                metrics: [
                    { label: 'Top N', value: 5 },
                    { label: 'Universe', value: 'Watchlist' },
                    { label: 'Screener', value: 'Scoring' }
                ],
                settings: {
                    top_n: 5, universe_mode: 'watchlist', market_screener_max: 200,
                    adx_min: 20, rsi_low: 30, rsi_high: 70, volume_ratio_min: 1.2
                },
                outputs: { last_run: null, candidates_found: 0, queue_length: 0 },
                blockers: [], decisions: []
            },
            {
                id: 'analysis', name: 'Analysis', icon: 'brain',
                desc: 'Multi-agent LLM debate (Fundamentals, Sentiment, Technicals, News) → Bull/Bear → Research Manager → Trader → Risk Team.',
                route: '/pipeline/analysis', status: 'idle',
                metrics: [ { label: 'Agents', value: 4 }, { label: 'Debate Time', value: '~10 min' }, { label: 'Output', value: 'BUY/HOLD/SELL' } ],
                settings: { analysts: ['market','bull','bear','research'], debate_rounds: 3, temperature: 0.3, max_tokens: 4000 },
                outputs: { last_run: null, consensus: null, confidence: null, report_path: null },
                blockers: [], decisions: []
            },
            {
                id: 'fusion', name: 'Fusion', icon: 'merge',
                desc: 'Hybrid scoring combining quant gate (technical validation) + LLM gate (rating parsing) with configurable thresholds.',
                route: '/pipeline/fusion', status: 'idle',
                metrics: [ { label: 'Entry Thresh', value: 0.5 }, { label: 'Quant Min', value: 60 }, { label: 'LLM Conf', value: 0.7 } ],
                settings: { fusion_entry_threshold: 0.5, quant_min_score: 60, llm_high_confidence: 0.7, regime_filter: true },
                outputs: { last_run: null, fused_score: null, fused_pass: false, quant_score: null, llm_rating: null },
                blockers: [], decisions: []
            },
            {
                id: 'execution', name: 'Execution', icon: 'send',
                desc: 'ATR-based position sizing, paper/live order routing via Alpaca, guardrails: paper days ≥60, ablation positive, kill-switch clear.',
                route: '/pipeline/execution', status: 'blocked',
                metrics: [ { label: 'Paper Days', value: 0 }, { label: 'Mode', value: 'Paper' }, { label: 'Max Pos', value: 15 } ],
                settings: {
                    trading_mode: 'paper', allow_live_auto_execute: false, min_paper_days: 60,
                    require_positive_ablation: true, risk_per_trade: 0.012, max_position_pct: 0.05, max_positions: 15
                },
                outputs: { last_order: null, fill_price: null, qty: null, order_id: null },
                blockers: [
                    { text: 'Paper trading days <strong>0 < 60</strong> required for auto-execute', code: 'insufficient_paper_days' },
                    { text: 'Live auto-execute <strong>disabled</strong> (FIRM_ALLOW_LIVE_AUTO_EXECUTE=false)', code: 'live_mode_not_allowed' },
                    { text: 'Positive ablation review <strong>required</strong> before execution', code: 'ablation_required' }
                ],
                decisions: [
                    { text: 'Override paper days requirement for demo mode?', code: 'override_paper_days', type: 'toggle' },
                    { text: 'Enable live auto-execute (requires explicit confirmation)', code: 'enable_live', type: 'danger' }
                ]
            },
            {
                id: 'monitoring', name: 'Monitoring', icon: 'activity',
                desc: 'Position sync with Alpaca, real-time P&L tracking, sector limit enforcement, kill-switch monitoring (3% daily loss).',
                route: '/pipeline/monitoring', status: 'idle',
                metrics: [ { label: 'Sync Freq', value: '1 min' }, { label: 'Sectors', value: 'Max 3/sector' }, { label: 'Kill Switch', value: '3% DD' } ],
                settings: { sync_frequency: 60, sector_limit: 3, daily_loss_limit_pct: 0.03, position_alert_threshold: 0.1 },
                outputs: { positions_synced: 0, open_positions: 0, sector_exposure: {}, kill_switch_active: false },
                blockers: [], decisions: []
            },
            {
                id: 'reflection', name: 'Reflection', icon: 'refresh-cw',
                desc: 'End-of-day regime review, ablation tracking (quant vs LLM performance), lesson injection into memory for next cycle.',
                route: '/pipeline/reflection', status: 'idle',
                metrics: [ { label: 'Regime', value: 'Bear' }, { label: 'Lessons', value: 13 }, { label: 'Ablation', value: 'Weekly' } ],
                settings: { review_schedule: '16:00', ablation_window_days: 7, lesson_retention_days: 90 },
                outputs: { last_review: null, regime: 'bear', lessons_injected: 0, ablation_summary: null },
                blockers: [], decisions: []
            },
            {
                id: 'planning', name: 'Planning', icon: 'calendar',
                desc: 'Scheduler jobs (pre-market 9AM, midday 12PM, close 4PM), notification routing (Discord/email), next cycle queue preparation.',
                route: '/pipeline/planning', status: 'idle',
                metrics: [ { label: 'Jobs', value: 3 }, { label: 'Scheduler', value: 'Disabled' }, { label: 'Next', value: 'Pre-market' } ],
                settings: { scheduler_enabled: false, pre_market_time: '09:00', midday_time: '12:00', close_time: '16:00', notifications: { discord: true, email: false } },
                outputs: { next_job: 'pre_market', jobs_registered: 3, queue_prepared: false },
                blockers: [ { text: 'Scheduler <strong>disabled</strong> — no automated runs', code: 'scheduler_disabled' } ],
                decisions: [ { text: 'Enable scheduler for automated daily loop', code: 'enable_scheduler', type: 'primary' } ]
            }
        ];

        const icons = {
            search: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg>',
            brain: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 3 3h4a3 3 0 0 0 3-3V5a3 3 0 0 0-3-3h-4z"></path><path d="M8 14h8"></path><path d="M8 18h8"></path><path d="M8 10h8"></path></svg>',
            merge: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M8 4v16"></path><path d="M16 4v16"></path><path d="M12 4v16"></path><path d="M4 12h16"></path><path d="M4 16h16"></path><path d="M4 8h16"></path></svg>',
            send: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="22" y1="2" x2="11" y2="13"></line><polygon points="22 2 15 22 11 13 2 9 22 2"></polygon></svg>',
            activity: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline></svg>',
            'refresh-cw': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="1 4 1 10 7 10"></polyline><polyline points="23 20 23 14 17 14"></polyline><path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"></path></svg>',
            calendar: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect><line x1="16" y1="2" x2="16" y2="6"></line><line x1="8" y1="2" x2="8" y2="6"></line><line x1="3" y1="10" x2="21" y2="10"></line></svg>',
            arrow: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M12 5l7 7-7 7"></path></svg>'
        };

        const statusConfig = {
            idle: { label: 'Idle', class: 'idle', badge: 'pending' },
            running: { label: 'Running', class: 'running', badge: 'running' },
            blocked: { label: 'Blocked', class: 'blocked', badge: 'blocked' },
            warning: { label: 'Warning', class: 'warning', badge: 'warning' },
            success: { label: 'Complete', class: 'success', badge: 'success' }
        };

        let summaryPaperState = { days: 0, minDays: 60, allowed: false, mode: 'PAPER' };

        function renderSummary() {
            const container = document.getElementById('summaryBar');
            const running = modules.filter(m => m.status === 'running').length;
            const blocked = modules.filter(m => m.status === 'blocked').length;
            const success = modules.filter(m => m.status === 'success').length;
            const totalBlockers = modules.reduce((sum, m) => sum + m.blockers.length, 0);
            const totalDecisions = modules.reduce((sum, m) => sum + m.decisions.length, 0);

            container.innerHTML = `
                <div class="summary-card">
                    <span class="summary-label">Stages</span>
                    <span class="summary-value">${modules.length}</span>
                    <span class="summary-detail">${running} running · ${success} complete</span>
                </div>
                <div class="summary-card ${blocked > 0 ? 'blocked' : 'success'}">
                    <span class="summary-label">Blocked</span>
                    <span class="summary-value">${blocked}</span>
                    <span class="summary-detail">${totalBlockers} active blockers</span>
                </div>
                <div class="summary-card warning">
                    <span class="summary-label">Decisions</span>
                    <span class="summary-value">${totalDecisions}</span>
                    <span class="summary-detail">Awaiting input</span>
                </div>
                <div class="summary-card ${summaryPaperState.allowed ? 'success' : ''}">
                    <span class="summary-label">Paper Days</span>
                    <span class="summary-value" style="font-family: var(--font-mono);">${summaryPaperState.days} / ${summaryPaperState.minDays}</span>
                    <span class="summary-detail">${summaryPaperState.allowed ? summaryPaperState.mode + ' auto-exec ready' : 'Auto-execute locked'}</span>
                </div>
            `;
        }

        function renderPipeline() {
            const container = document.getElementById('pipelineFlow');
            container.innerHTML = modules.map((m, i) => {
                const cfg = statusConfig[m.status];
                const isLast = i === modules.length - 1;
                const connectorClass = m.status === 'running' ? 'has-running' : '';
                return `
                    <div class="pipeline-stage ${connectorClass}">
                        <a href="${m.route}" class="stage-card ${m.status}" data-module="${m.id}" role="listitem" tabindex="0" aria-label="Open ${m.name} configuration — currently ${cfg.label.toLowerCase()}">
                            <div class="stage-icon ${m.status === 'blocked' ? 'error' : m.status === 'warning' ? 'warning' : m.status === 'success' ? 'success' : m.status === 'running' ? 'running' : m.status === 'idle' ? 'pending' : ''}">
                                ${icons[m.icon]}
                            </div>
                            <div class="stage-content">
                                <div class="stage-header">
                                    <span class="stage-name">${m.name}</span>
                                    <span class="stage-badge ${cfg.badge}">${cfg.label}</span>
                                </div>
                                <p class="stage-desc">${m.desc}</p>
                                <div class="stage-metrics">
                                    ${m.metrics.map(met => '<span class="metric"><strong>' + met.label + ':</strong> ' + met.value + '</span>').join('')}
                                </div>
                            </div>
                            <div class="stage-actions">
                                <div class="stage-status">
                                    <span class="status-label">Status</span>
                                    <span class="status-value ${cfg.class}">${cfg.label}</span>
                                </div>
                                <button class="stage-btn ${m.status === 'blocked' ? 'primary' : ''}" onclick="event.stopPropagation(); window.location.href='${m.route}'">
                                    ${m.status === 'blocked' ? 'Resolve' : m.status === 'running' ? 'View Live' : 'Configure'}
                                    ${icons.arrow}
                                </button>
                            </div>
                        </a>
                        ${!isLast ? '<div class="stage-arrow">' + icons.arrow + '</div>' : ''}
                    </div>
                `;
            }).join('');
        }

        function renderAlerts() {
            const container = document.getElementById('alertsPanel');
            const allBlockers = modules.flatMap(m => m.blockers.map(b => ({ ...b, module: m.name, moduleId: m.id })));
            const allDecisions = modules.flatMap(m => m.decisions.map(d => ({ ...d, module: m.name, moduleId: m.id })));

            if (allBlockers.length === 0 && allDecisions.length === 0) {
                container.innerHTML = '';
                return;
            }

            container.innerHTML = `
                ${allBlockers.length > 0 ? `
                <div class="alert-card blockers">
                    <div class="alert-header">
                        <div class="alert-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg></div>
                        <span class="alert-title">Execution Blockers</span>
                        <span class="alert-count">${allBlockers.length}</span>
                    </div>
                    <div class="alert-list">
                        ${allBlockers.map(b => `
                            <div class="alert-item">
                                <span class="alert-dot"></span>
                                <div><strong>${b.module}:</strong> ${b.text}</div>
                            </div>
                        `).join('')}
                    </div>
                </div>
                ` : ''}
                ${allDecisions.length > 0 ? `
                <div class="alert-card decisions">
                    <div class="alert-header">
                        <div class="alert-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path><line x1="12" y1="9" x2="12" y2="13"></line><line x1="12" y1="17" x2="12.01" y2="17"></line></svg></div>
                        <span class="alert-title">Decision Points</span>
                        <span class="alert-count">${allDecisions.length}</span>
                    </div>
                    <div class="alert-list">
                        ${allDecisions.map(d => `
                            <div class="alert-item">
                                <span class="alert-dot"></span>
                                <div><strong>${d.module}:</strong> ${d.text} <code>${d.code}</code></div>
                            </div>
                        `).join('')}
                    </div>
                </div>
                ` : ''}
            `;
        }

        function updateSystemStatus() {
            const dot = document.getElementById('statusDot');
            const text = document.getElementById('statusText');
            const blocked = modules.some(m => m.status === 'blocked');
            const running = modules.some(m => m.status === 'running');

            if (blocked) {
                dot.className = 'status-dot error';
                text.textContent = 'Execution Blocked';
            } else if (running) {
                dot.className = 'status-dot running';
                text.textContent = 'Pipeline Running';
            } else {
                dot.className = 'status-dot warning';
                text.textContent = 'System Idle';
            }
        }

        function showToast(message, type = 'info') {
            const container = document.getElementById('toastContainer');
            const toast = document.createElement('div');
            toast.className = `toast ${type}`;
            const iconSvg = type === 'success' ? '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg>' :
                             type === 'error' ? '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><circle cx="12" cy="12" r="10"></circle><line x1="15" y1="9" x2="9" y2="15"></line><line x1="9" y1="9" x2="15" y2="15"></line></svg>' :
                             type === 'warning' ? '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path><line x1="12" y1="9" x2="12" y2="13"></line><line x1="12" y1="17" x2="12.01" y2="17"></line></svg>' :
                             '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line></svg>';
            toast.innerHTML = `<span class="toast-icon">${iconSvg}</span><span>${message}</span>`;
            container.appendChild(toast);
            setTimeout(() => {
                toast.style.animation = 'toast-out 0.3s ease-in forwards';
                setTimeout(() => toast.remove(), 300);
            }, 3500);
        }

        function bindStageCards() {
            document.querySelectorAll('.stage-card').forEach(card => {
                card.setAttribute('role', 'button');
                card.setAttribute('tabindex', '0');
            });
        }

        renderSummary();
        renderPipeline();
        renderAlerts();
        updateSystemStatus();
        bindStageCards();

        async function hydrateLivePipeline() {
            try {
                const [cfgRes, regRes, schRes, ksRes, dbRes] = await Promise.all([
                    fetch('/api/firm/config'),
                    fetch('/api/firm/regime'),
                    fetch('/api/firm/scheduler'),
                    fetch('/api/firm/killswitch'),
                    fetch('/api/firm/db-stats')
                ]);
                const cfg = cfgRes.ok ? await cfgRes.json() : null;
                const reg = regRes.ok ? await regRes.json() : null;
                const sch = schRes.ok ? await schRes.json() : null;
                const ks = ksRes.ok ? await ksRes.json() : null;
                const db = dbRes.ok ? await dbRes.json() : null;

                const byId = Object.fromEntries(modules.map(m => [m.id, m]));
                if (cfg) {
                    if (byId.discovery) {
                        byId.discovery.metrics = [
                            { label: 'Top N', value: cfg.premarket_screen_top_n ?? 5 },
                            { label: 'Universe', value: cfg.universe_mode || 'watchlist' },
                            { label: 'Screener', value: (cfg.screener && cfg.screener.mode) || 'scoring' }
                        ];
                    }
                    if (byId.fusion) {
                        byId.fusion.metrics = [
                            { label: 'Entry Thresh', value: cfg.fusion_entry_threshold ?? 0.5 },
                            { label: 'Quant Min', value: cfg.quant_min_score ?? 60 },
                            { label: 'Max Pos', value: cfg.max_positions ?? 15 }
                        ];
                    }
                    if (byId.execution) {
                        const modeLabel = (cfg.trading_mode || 'paper').toUpperCase();
                        const allowed = Boolean(cfg.can_execute && cfg.can_execute.allowed);
                        const paperDays = cfg.paper_trading_days ?? 0;
                        const minDays = cfg.min_paper_days ?? 60;
                        summaryPaperState = { days: paperDays, minDays: minDays, allowed: allowed, mode: modeLabel };
                        byId.execution.status = allowed ? 'idle' : 'blocked';
                        byId.execution.metrics = [
                            { label: 'Mode', value: modeLabel },
                            { label: 'Paper Exec', value: allowed ? 'Allowed' : 'Locked' },
                            { label: 'Max Pos', value: cfg.max_positions ?? 15 }
                        ];
                        const liveBlockers = [];
                        if (paperDays < minDays) {
                            liveBlockers.push({ text: 'Paper trading days <strong>' + paperDays + ' &lt; ' + minDays + '</strong> required for auto-execute', code: 'insufficient_paper_days' });
                        }
                        if (cfg.require_positive_ablation && !cfg.ablation_positive) {
                            liveBlockers.push({ text: 'Positive ablation review <strong>required</strong> before execution', code: 'ablation_required' });
                        }
                        if (!allowed && cfg.can_execute && cfg.can_execute.reason && liveBlockers.length === 0) {
                            const safeReason = String(cfg.can_execute.reason).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
                            liveBlockers.push({ text: 'Execution gate: <strong>' + safeReason + '</strong>', code: 'execution_gate' });
                        }
                        if (cfg.trading_mode === 'live' && !cfg.allow_live_auto_execute) {
                            liveBlockers.push({ text: 'Live auto-execute <strong>disabled</strong> (FIRM_ALLOW_LIVE_AUTO_EXECUTE=false)', code: 'live_mode_not_allowed' });
                        }
                        byId.execution.blockers = liveBlockers;
                    }
                }
                if (reg && byId.reflection) {
                    const tables = (db && db.tables) || {};
                    byId.reflection.metrics = [
                        { label: 'Regime', value: (reg.label || 'unknown').toUpperCase() },
                        { label: 'Lessons', value: tables.lessons ?? 0 },
                        { label: 'Ablation', value: tables.ablation_snapshots ?? 0 }
                    ];
                }
                if (ks && byId.monitoring) {
                    const tables = (db && db.tables) || {};
                    const active = Boolean(ks.new_buy_blocked || ks.triggered || ks.blocked);
                    byId.monitoring.status = active ? 'blocked' : 'idle';
                    byId.monitoring.metrics = [
                        { label: 'Positions', value: tables.positions ?? 0 },
                        { label: 'Kill Switch', value: active ? 'ACTIVE' : 'Clear' },
                        { label: 'Events', value: tables.kill_switch_events ?? 0 }
                    ];
                }
                if (sch && byId.planning) {
                    const running = Boolean(sch.running);
                    byId.planning.status = running ? 'running' : 'idle';
                    byId.planning.metrics = [
                        { label: 'Jobs', value: 3 },
                        { label: 'Scheduler', value: running ? 'Running' : (sch.enabled ? 'Stopped' : 'Disabled') },
                        { label: 'Next', value: 'Pre-market' }
                    ];
                    byId.planning.blockers = running ? [] : [
                        { text: 'Scheduler <strong>' + (sch.enabled ? 'stopped' : 'disabled') + '</strong> — no automated daily runs', code: 'scheduler_disabled' }
                    ];
                }

                renderSummary();
                renderPipeline();
                renderAlerts();
                updateSystemStatus();
                bindStageCards();
            } catch (_) {
                // Keep static fallback snapshot if backend is offline
            }
        }
        hydrateLivePipeline();

        // Keyboard navigation
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' || e.key === ' ') {
                const focused = document.activeElement;
                if (focused && focused.classList.contains('stage-card')) {
                    e.preventDefault(); focused.click();
                }
            }
        });

        // Expose for detail pages
        window.pipelineAPI = { modules, showToast };
    </script>
</body>
</html>'''

_STATIC.mkdir(parents=True, exist_ok=True)
with open(_STATIC / "pipeline.html", "w", encoding="utf-8") as f:
    f.write(main_html)

print("Main pipeline page written")

# ============================================================================
# DETAIL PAGE TEMPLATE — Impeccable Edition
# ============================================================================
detail_template = r'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{name} — Trading Pipeline</title>
    <meta name="description" content="{desc}">
    <style>
        :root {
            --bg: #080c12; --bg-elevated: #0e141c; --panel: #121a24; --panel-hover: #162030;
            --border: #1e2a3a; --border-bright: #2a3d52; --text: #ecf0f4; --text-muted: #8899aa;
            --text-dim: #708898; --accent: #3b82f6; --accent-strong: #2563eb; --accent-dim: #1e40af;
            --accent-glow: rgba(59, 130, 246, 0.4); --accent-subtle: rgba(59, 130, 246, 0.08);
            --green: #22c55e; --green-dim: #16a34a; --green-glow: rgba(34, 197, 94, 0.35); --green-subtle: rgba(34, 197, 94, 0.08);
            --red: #ef4444; --red-dim: #dc2626; --red-glow: rgba(239, 68, 68, 0.35); --red-subtle: rgba(239, 68, 68, 0.08);
            --yellow: #f59e0b; --yellow-dim: #d97706; --yellow-glow: rgba(245, 158, 11, 0.35); --yellow-subtle: rgba(245, 158, 11, 0.08);
            --purple: #a855f7; --purple-glow: rgba(168, 85, 247, 0.35); --purple-subtle: rgba(168, 85, 247, 0.08);
            --radius-sm: 8px; --radius-md: 12px; --radius-lg: 18px; --radius-xl: 24px;
            --shadow-xs: 0 1px 2px rgba(0,0,0,0.3); --shadow-sm: 0 2px 8px rgba(0,0,0,0.3);
            --shadow-md: 0 8px 24px rgba(0,0,0,0.35); --shadow-lg: 0 16px 48px rgba(0,0,0,0.4);
            --shadow-xl: 0 24px 64px rgba(0,0,0,0.5);
            --transition-fast: 120ms ease-out; --transition: 200ms ease-out; --transition-slow: 350ms ease-out;
            --font-mono: 'JetBrains Mono', 'Fira Code', 'SF Mono', Menlo, monospace;
            --font-ui: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            --font-display: 'Space Grotesk', var(--font-ui);
            --container-max: 1200px; --header-h: 72px;
            --focus-ring: 0 0 0 3px var(--accent-glow);
        }

        @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&display=swap');

        *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
        html {{ scroll-behavior: smooth; }}
        @media (prefers-reduced-motion: reduce) {{ html {{ scroll-behavior: auto; }} }}

        body {{
            background: var(--bg);
            background-color: #06090e;
            color: var(--text); font-family: var(--font-ui);
            line-height: 1.65; min-height: 100vh; -webkit-font-smoothing: antialiased;
        }}
        body::before {{
            content: ''; position: fixed; inset: 0;
            background: radial-gradient(ellipse 90% 60% at 40% -10%, var(--accent-subtle), transparent 60%),
                        radial-gradient(ellipse 70% 50% at 110% 110%, var(--purple-subtle), transparent 60%),
                        linear-gradient(180deg, var(--bg) 0%, #0a1018 100%);
            pointer-events: none; z-index: -2;
        }}
        body::after {{
            content: ''; position: fixed; inset: 0;
            background-image: linear-gradient(rgba(59,130,246,0.015) 1px, transparent 1px),
                              linear-gradient(90deg, rgba(59,130,246,0.015) 1px, transparent 1px);
            background-size: 80px 80px; pointer-events: none; z-index: -1;
            mask-image: radial-gradient(ellipse at center, black 30%, transparent 80%);
        }}

        ::-webkit-scrollbar {{ width: 8px; height: 8px; }}
        ::-webkit-scrollbar-track {{ background: var(--bg); }}
        ::-webkit-scrollbar-thumb {{ background: var(--border-bright); border-radius: 4px; border: 2px solid var(--bg); }}
        ::-webkit-scrollbar-thumb:hover {{ background: var(--accent); }}

        ::selection {{ background: var(--accent-subtle); color: var(--text); }}
        :focus-visible {{ outline: none; box-shadow: var(--focus-ring); border-radius: var(--radius-sm); }}

        .header {{
            position: sticky; top: 0; z-index: 100; height: var(--header-h);
            background: linear-gradient(180deg, rgba(8,12,18,0.98) 0%, rgba(8,12,18,0.85) 100%);
            backdrop-filter: blur(20px) saturate(180%); border-bottom: 1px solid var(--border);
        }}
        .header-inner {{ max-width: var(--container-max); margin: 0 auto; height: 100%; display: flex; align-items: center; justify-content: space-between; gap: 24px; padding: 0 24px; }}
        .brand {{ display: flex; align-items: center; gap: 14px; text-decoration: none; color: var(--text); padding: 8px 12px 8px 8px; border-radius: var(--radius-md); transition: var(--transition-fast); }}
        .brand:hover {{ background: var(--accent-subtle); }}
        .brand-mark {{ width: 44px; height: 44px; border-radius: var(--radius-sm); background: linear-gradient(135deg, var(--accent) 0%, var(--purple) 100%); display: flex; align-items: center; justify-content: center; font-family: var(--font-display); font-weight: 700; font-size: 1.2rem; letter-spacing: -0.03em; color: white; box-shadow: var(--shadow-md), 0 0 0 1px rgba(255,255,255,0.05), 0 0 24px var(--accent-glow); position: relative; overflow: hidden; }}
        .brand-mark::before {{ content: ''; position: absolute; inset: 0; background: linear-gradient(135deg, rgba(255,255,255,0.2) 0%, transparent 50%); opacity: 0; transition: var(--transition); }}
        .brand:hover .brand-mark::before {{ opacity: 1; }}
        .brand-text {{ display: flex; flex-direction: column; line-height: 1.15; }}
        .brand-title {{ font-family: var(--font-display); font-size: 1.1rem; font-weight: 600; letter-spacing: -0.02em; background: linear-gradient(90deg, var(--text) 0%, var(--text-muted) 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; }}
        .brand-subtitle {{ font-size: 0.6rem; color: var(--text-dim); text-transform: uppercase; letter-spacing: 0.12em; font-weight: 500; }}
        .nav {{ display: flex; align-items: center; gap: 6px; }}
        .nav-link {{ padding: 10px 18px; border-radius: var(--radius-md); font-size: 0.82rem; font-weight: 500; color: var(--text-muted); text-decoration: none; transition: var(--transition-fast); border: 1px solid transparent; position: relative; }}
        .nav-link::after {{ content: ''; position: absolute; bottom: 8px; left: 50%; width: 0; height: 2px; background: var(--accent); border-radius: 1px; transition: var(--transition); transform: translateX(-50%); }}
        .nav-link:hover {{ color: var(--text); background: var(--panel); border-color: var(--border); }}
        .nav-link:hover::after {{ width: 60%; }}
        .nav-link.active {{ color: var(--accent); background: var(--accent-subtle); border-color: rgba(59,130,246,0.2); }}
        .nav-link.active::after {{ width: 60%; }}

        .main {{ max-width: var(--container-max); margin: 0 auto; padding: 40px 24px 80px; }}
        .page-header {{ display: flex; align-items: flex-start; justify-content: space-between; gap: 24px; margin-bottom: 40px; flex-wrap: wrap; }}
        .page-title-row {{ display: flex; align-items: center; gap: 18px; }}
        .page-icon {{ width: 64px; height: 64px; border-radius: var(--radius-md); background: linear-gradient(135deg, var(--accent) 0%, var(--purple) 100%); display: flex; align-items: center; justify-content: center; flex-shrink: 0; position: relative; overflow: hidden; }}
        .page-icon::before {{ content: ''; position: absolute; inset: 0; background: linear-gradient(135deg, rgba(255,255,255,0.15) 0%, transparent 50%); }}
        .page-icon svg {{ width: 32px; height: 32px; color: white; z-index: 1; }}
        .page-title {{ font-family: var(--font-display); font-size: clamp(1.75rem, 3vw, 2.25rem); font-weight: 700; letter-spacing: -0.03em; background: linear-gradient(90deg, var(--text) 0%, var(--text-muted) 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; }}
        .page-subtitle {{ color: var(--text-muted); font-size: 1rem; max-width: 64ch; margin-top: 6px; line-height: 1.7; }}
        .back-btn {{ display: inline-flex; align-items: center; gap: 8px; padding: 10px 18px; background: transparent; border: 1px solid var(--border); border-radius: var(--radius-md); font-size: 0.82rem; font-weight: 500; color: var(--text-muted); text-decoration: none; transition: var(--transition-fast); white-space: nowrap; }}
        .back-btn:hover {{ background: var(--panel); border-color: var(--accent); color: var(--accent); }}
        .back-btn:focus-visible {{ outline: none; box-shadow: var(--focus-ring); }}

        .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }}
        @media (max-width: 900px) {{ .grid-2 {{ grid-template-columns: 1fr; }} .page-header {{ flex-direction: column; align-items: stretch; }} .back-btn {{ align-self: flex-start; }} }}

        .panel {{ background: linear-gradient(180deg, var(--panel) 0%, var(--bg-elevated) 100%); border: 1px solid var(--border); border-radius: var(--radius-xl); padding: 28px; transition: var(--transition); }}
        .panel:hover {{ border-color: var(--border-bright); }}
        .panel-title {{ display: flex; align-items: center; gap: 10px; font-size: 0.65rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.1em; color: var(--text-dim); margin-bottom: 24px; padding-bottom: 14px; border-bottom: 1px solid var(--border); }}
        .panel-title svg {{ width: 20px; height: 20px; color: var(--accent); flex-shrink: 0; }}

        .section {{ margin-bottom: 32px; }}

        /* Settings */
        .setting-group {{ margin-bottom: 22px; }}
        .setting-label {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; gap: 16px; flex-wrap: wrap; }}
        .setting-name {{ font-size: 0.875rem; font-weight: 500; }}
        .setting-hint {{ font-size: 0.68rem; color: var(--text-dim); font-style: italic; max-width: 300px; }}
        .input-row {{ display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }}
        input[type="text"], input[type="number"], select, textarea {{
            background: var(--bg); border: 1px solid var(--border); border-radius: var(--radius-md);
            padding: 12px 16px; font-size: 0.875rem; font-family: var(--font-mono); color: var(--text);
            transition: var(--transition-fast); min-width: 0;
        }}
        input:focus, select:focus, textarea:focus {{ outline: none; border-color: var(--accent); box-shadow: var(--focus-ring); }}
        input[type="number"] {{ width: 120px; }}
        input[type="text"] {{ flex: 1; min-width: 200px; max-width: 360px; }}
        select {{ min-width: 200px; cursor: pointer; }}
        textarea {{ min-height: 100px; width: 100%; resize: vertical; font-family: var(--font-ui); line-height: 1.7; }}

        .toggle {{ position: relative; width: 56px; height: 30px; flex-shrink: 0; }}
        .toggle input {{ opacity: 0; width: 0; height: 0; }}
        .toggle-slider {{ position: absolute; cursor: pointer; inset: 0; background: var(--border); border-radius: 30px; transition: var(--transition-fast); border: 1px solid var(--border); }}
        .toggle-slider::before {{ position: absolute; content: ""; height: 22px; width: 22px; left: 3px; bottom: 3px; background: white; border-radius: 50%; transition: var(--transition-fast); box-shadow: var(--shadow-sm); }}
        .toggle input:checked + .toggle-slider {{ background: var(--accent); border-color: var(--accent); }}
        .toggle input:checked + .toggle-slider::before {{ transform: translateX(26px); }}
        .toggle input:focus-visible + .toggle-slider {{ outline: none; box-shadow: var(--focus-ring); }}

        .btn-row {{ display: flex; gap: 12px; margin-top: 28px; padding-top: 22px; border-top: 1px solid var(--border); flex-wrap: wrap; }}
        .btn {{ display: inline-flex; align-items: center; justify-content: center; gap: 8px; padding: 14px 28px; border-radius: var(--radius-md); font-size: 0.875rem; font-weight: 600; cursor: pointer; transition: var(--transition-fast); border: none; font-family: var(--font-ui); }}
        .btn:active {{ transform: scale(0.98); }}
        .btn:disabled {{ opacity: 0.5; cursor: not-allowed; transform: none; }}
        .btn-primary {{ background: linear-gradient(135deg, var(--accent) 0%, var(--accent-strong) 100%); color: white; box-shadow: 0 4px 16px var(--accent-glow); }}
        .btn-primary:hover {{ transform: translateY(-2px); box-shadow: 0 8px 24px var(--accent-glow); }}
        .btn-secondary {{ background: var(--panel); border: 1px solid var(--border); color: var(--text); }}
        .btn-secondary:hover {{ background: var(--panel-hover); border-color: var(--accent); color: var(--accent); }}
        .btn-danger {{ background: var(--red); color: white; box-shadow: 0 4px 16px var(--red-glow); }}
        .btn-danger:hover {{ background: var(--red-dim); transform: translateY(-2px); box-shadow: 0 8px 24px var(--red-glow); }}

        /* Outputs */
        .output-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 14px; }}
        .output-item {{ background: var(--bg); border: 1px solid var(--border); border-radius: var(--radius-md); padding: 18px; transition: var(--transition-fast); }}
        .output-item:hover {{ border-color: var(--border-bright); }}
        .output-label {{ font-size: 0.62rem; color: var(--text-dim); text-transform: uppercase; letter-spacing: 0.1em; margin-bottom: 8px; font-weight: 600; }}
        .output-value {{ font-size: 1.05rem; font-weight: 600; font-family: var(--font-mono); color: var(--text); word-break: break-word; line-height: 1.4; }}
        .output-value.empty {{ color: var(--text-muted); font-style: italic; font-weight: 400; }}
        .output-value.success {{ color: var(--green); }}
        .output-value.warning {{ color: var(--yellow); }}
        .output-value.error {{ color: var(--red); }}

        /* Status badge */
        .status-badge {{ display: inline-flex; align-items: center; gap: 6px; padding: 8px 16px; border-radius: 100px; font-size: 0.65rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.06em; border: 1px solid; }}
        .status-badge.idle {{ background: rgba(90,106,122,0.15); color: var(--text-muted); border-color: var(--text-muted); }}
        .status-badge.running {{ background: var(--accent-subtle); color: var(--accent); border-color: var(--accent); }}
        .status-badge.blocked {{ background: var(--red-subtle); color: var(--red); border-color: var(--red); }}
        .status-badge.success {{ background: var(--green-subtle); color: var(--green); border-color: var(--green); }}

        /* Blockers / Decisions */
        .blocker-list, .decision-list {{ display: flex; flex-direction: column; gap: 12px; }}
        .blocker-item, .decision-item {{ display: flex; align-items: flex-start; gap: 14px; padding: 16px; background: var(--bg); border: 1px solid var(--border); border-radius: var(--radius-md); transition: var(--transition-fast); }}
        .blocker-item:hover, .decision-item:hover {{ border-color: var(--border-bright); }}
        .blocker-item {{ border-left: 4px solid var(--red); }}
        .decision-item {{ border-left: 4px solid var(--yellow); }}
        .item-dot {{ width: 12px; height: 12px; border-radius: 50%; margin-top: 2px; flex-shrink: 0; }}
        .blocker-item .item-dot {{ background: var(--red); box-shadow: 0 0 12px var(--red-glow); }}
        .decision-item .item-dot {{ background: var(--yellow); box-shadow: 0 0 12px var(--yellow-glow); }}
        .item-content {{ flex: 1; min-width: 0; }}
        .item-title {{ font-weight: 600; margin-bottom: 6px; line-height: 1.4; }}
        .item-desc {{ font-size: 0.82rem; color: var(--text-muted); line-height: 1.6; }}
        .item-code {{ font-family: var(--font-mono); font-size: 0.68rem; background: var(--bg-elevated); padding: 2px 8px; border-radius: 4px; color: var(--accent); border: 1px solid var(--border); display: inline-block; margin-top: 4px; }}

        /* Module info */
        .info-row {{ display: flex; justify-content: space-between; padding: 12px 0; border-bottom: 1px solid var(--border); align-items: center; gap: 16px; flex-wrap: wrap; }}
        .info-row:last-child {{ border-bottom: none; }}
        .info-label {{ color: var(--text-muted); font-size: 0.875rem; }}
        .info-value {{ font-family: var(--font-mono); font-size: 0.82rem; color: var(--text); text-align: right; word-break: break-word; max-width: 60%; }}

        /* Toast */
        .toast-container {{ position: fixed; bottom: 24px; right: 24px; z-index: 1000; display: flex; flex-direction: column; gap: 10px; pointer-events: none; }}
        .toast {{ pointer-events: auto; display: flex; align-items: center; gap: 12px; padding: 14px 20px; background: var(--panel); border: 1px solid var(--border); border-radius: var(--radius-md); font-size: 0.82rem; font-weight: 500; box-shadow: var(--shadow-lg); animation: toast-in 0.35s ease-out; max-width: 360px; border-left: 3px solid var(--accent); }}
        .toast.success {{ border-left-color: var(--green); }} .toast.error {{ border-left-color: var(--red); }} .toast.warning {{ border-left-color: var(--yellow); }}
        .toast .toast-icon {{ width: 20px; height: 20px; flex-shrink: 0; }}
        .toast.success .toast-icon {{ color: var(--green); }} .toast.error .toast-icon {{ color: var(--red); }} .toast.warning .toast-icon {{ color: var(--yellow); }}
        @keyframes toast-in {{ from {{ opacity: 0; transform: translateX(100px); }} to {{ opacity: 1; transform: translateX(0); }} }}
        @keyframes toast-out {{ from {{ opacity: 1; transform: translateX(0); }} to {{ opacity: 0; transform: translateX(100px); }} }}

        @media (prefers-reduced-motion: reduce) {{ *, *::before, *::after {{ animation-duration: 0.01ms !important; transition-duration: 0.01ms !important; }} }}
        .skip-link {{ position: absolute; left: -9999px; top: 8px; z-index: 9999; background: var(--accent); color: #fff; padding: 8px 14px; border-radius: var(--radius-sm); font-weight: 600; text-decoration: none; }}
        .skip-link:focus {{ left: 16px; outline: none; box-shadow: var(--focus-ring); }}
        input, select, textarea {{ color-scheme: dark; }}
    </style>
</head>
<body>
    <a href="#main-content" class="skip-link">Skip to main content</a>
    <header class="header" role="banner">
        <div class="header-inner">
            <a href="/pipeline" class="brand" aria-label="Back to Pipeline Overview">
                <div class="brand-mark">TA</div>
                <div class="brand-text">
                    <span class="brand-title">TradingAgents</span>
                    <span class="brand-subtitle">Autonomous Trading Firm</span>
                </div>
            </a>
            <nav class="nav" aria-label="Main navigation">
                <a href="/" class="nav-link">Research</a>
                <a href="/firm" class="nav-link">Firm Dashboard</a>
                <a href="/pipeline" class="nav-link active" aria-current="page">Pipeline</a>
                <a href="/docs/MODELS.md" class="nav-link">Docs</a>
            </nav>
        </div>
    </header>

    <main id="main-content" class="main" role="main">
        <div class="page-header">
            <div class="page-title-row">
                <div class="page-icon">{icon}</div>
                <div>
                    <h1 class="page-title">{name}</h1>
                    <p class="page-subtitle">{desc}</p>
                </div>
            </div>
            <a href="/pipeline" class="back-btn">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5"></path><polyline points="12 19 5 12 12 5"></polyline></svg>
                Back to Pipeline
            </a>
        </div>

        <div class="grid-2">
            <div>
                <section class="section">
                    <div class="panel">
                        <h2 class="panel-title"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"></circle><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"></path></svg> Settings</h2>
                        {settings_html}
                        <div class="btn-row">
                            <button class="btn btn-primary" onclick="saveSettings()"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"></path><polyline points="17 21 17 13 7 13 7 21"></polyline><polyline points="7 3 7 8 15 8"></polyline></svg> Save Settings</button>
                            <button class="btn btn-secondary" onclick="resetSettings()"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="1 4 1 10 7 10"></polyline><polyline points="23 20 23 14 17 14"></polyline><path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"></path></svg> Reset to Defaults</button>
                        </div>
                    </div>
                </section>

                {blockers_html}
                {decisions_html}
            </div>

            <div>
                <section class="section">
                    <div class="panel">
                        <h2 class="panel-title"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline></svg> Live Outputs</h2>
                        <div class="output-grid" id="outputsGrid">
                            {outputs_html}
                        </div>
                        {action_html}
                    </div>
                </section>

                <section class="section">
                    <div class="panel">
                        <h2 class="panel-title"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line><polyline points="10 9 9 9 8 9"></polyline></svg> Module Info</h2>
                        <div style="display: flex; flex-direction: column; gap: 8px;">
                            <div class="info-row"><span class="info-label">Status</span><span id="moduleStatusBadge" class="status-badge {status_class}">{status_label}</span></div>
                            <div class="info-row"><span class="info-label">Route</span><code class="info-value" style="font-size: 0.75rem; background: var(--bg); padding: 4px 10px; border-radius: var(--radius-sm); border: 1px solid var(--border);">{route}</code></div>
                            <div class="info-row"><span class="info-label">Backend Module</span><code class="info-value" style="font-size: 0.75rem; background: var(--bg); padding: 4px 10px; border-radius: var(--radius-sm); border: 1px solid var(--border);">{backend_module}</code></div>
                            <div class="info-row"><span class="info-label">Config Source</span><code class="info-value" style="font-size: 0.75rem; background: var(--bg); padding: 4px 10px; border-radius: var(--radius-sm); border: 1px solid var(--border);">firm/config.py + .env</code></div>
                        </div>
                    </div>
                </section>
            </div>
        </div>
    </main>

    <div class="toast-container" id="toastContainer" aria-live="polite" aria-atomic="true"></div>

    <script>
        const moduleId = '{id}';
        const defaultSettings = {settings_json};
        let currentSettings = Object.assign({}, defaultSettings);

        const KEY_TO_BACKEND = {{
            top_n: 'premarket_screen_top_n',
            universe_mode: 'universe_mode',
            market_screener_max: 'market_screener_max',
            adx_min: 'screener_adx_min',
            rsi_low: 'screener_rsi_low',
            rsi_high: 'screener_rsi_high',
            volume_ratio_min: 'screener_volume_ratio_min',
            fusion_entry_threshold: 'fusion_entry_threshold',
            quant_min_score: 'quant_min_score',
            risk_per_trade: 'risk_per_trade',
            max_position_pct: 'max_position_pct',
            max_positions: 'max_positions',
            daily_loss_limit_pct: 'daily_loss_limit_pct'
        }};

        function extractSettingValue(entry) {{
            if (entry && typeof entry === 'object' && !Array.isArray(entry)) {{
                if ('value' in entry) return entry.value;
                if ('checked' in entry) return Boolean(entry.checked);
            }}
            return entry;
        }}

        function isReadonlyKey(key) {{
            return Boolean(defaultSettings[key] && defaultSettings[key].readonly);
        }}

        // Deep merge utility - fixes the shallow merge bug while preserving readonly safety locks
        function deepMerge(target, source) {{
            const result = Object.assign({}, target);
            for (const key of Object.keys(source)) {{
                if (isReadonlyKey(key)) continue;
                if (source[key] && typeof source[key] === 'object' && !Array.isArray(source[key]) &&
                    target[key] && typeof target[key] === 'object' && !Array.isArray(target[key])) {{
                    result[key] = deepMerge(target[key], source[key]);
                }} else {{
                    result[key] = source[key];
                }}
            }}
            return result;
        }}

        async function loadSettings() {{
            const saved = localStorage.getItem('pipeline_settings_' + moduleId);
            if (saved) {{
                try {{ currentSettings = deepMerge(defaultSettings, JSON.parse(saved)); }} catch (e) {{}}
            }}
            try {{
                const res = await fetch('/api/firm/settings');
                if (res.ok) {{
                    const data = await res.json();
                    const tunables = (data && data.settings) || {{}};
                    const ro = (data && data.read_only) || {{}};
                    Object.keys(defaultSettings).forEach(localKey => {{
                        const backendKey = KEY_TO_BACKEND[localKey] || localKey;
                        if (tunables[backendKey] && 'value' in tunables[backendKey]) {{
                            currentSettings[localKey] = tunables[backendKey].value;
                            const el = document.getElementById('setting_' + localKey);
                            if (el && tunables[backendKey].editable === false) {{
                                el.disabled = true;
                                const grp = el.closest('.setting-group');
                                const hintEl = grp ? grp.querySelector('.setting-hint') : null;
                                if (hintEl && tunables[backendKey].env_key && !hintEl.dataset.envLocked) {{
                                    hintEl.dataset.envLocked = '1';
                                    hintEl.innerHTML += ' <span style="color:#fbbf24;font-weight:500;">· Locked by ' + tunables[backendKey].env_key + ' in .env</span>';
                                }}
                            }}
                        }} else if (ro[backendKey] && 'value' in ro[backendKey]) {{
                            currentSettings[localKey] = ro[backendKey].value;
                        }}
                    }});
                }}
            }} catch (_) {{}}
            renderSettings();
            hydrateDetailOutputs();
        }}

        function renderSettings() {{
            Object.keys(currentSettings).forEach(key => {{
                const el = document.getElementById('setting_' + key);
                if (el) {{
                    const val = extractSettingValue(currentSettings[key]);
                    if (el.type === 'checkbox') {{ el.checked = Boolean(val); }}
                    else {{ el.value = val; }}
                    if (isReadonlyKey(key)) {{ el.disabled = true; }}
                }}
            }});
        }}

        async function saveSettings() {{
            const backendPatch = {{}};
            Object.keys(currentSettings).forEach(key => {{
                if (isReadonlyKey(key)) return;
                const el = document.getElementById('setting_' + key);
                if (el && !el.disabled) {{
                    let val;
                    if (el.type === 'checkbox') {{ val = el.checked; }}
                    else if (el.tagName === 'SELECT') {{ val = el.value; }}
                    else if (el.type === 'number') {{ val = parseFloat(el.value); if (Number.isNaN(val)) val = 0; }}
                    else {{ val = el.value; }}
                    currentSettings[key] = val;
                    if (KEY_TO_BACKEND[key]) {{
                        backendPatch[KEY_TO_BACKEND[key]] = val;
                    }}
                }}
            }});
            const localCopy = {{}};
            Object.keys(currentSettings).forEach(k => {{
                if (!isReadonlyKey(k)) localCopy[k] = extractSettingValue(currentSettings[k]);
            }});
            localStorage.setItem('pipeline_settings_' + moduleId, JSON.stringify(localCopy));

            if (Object.keys(backendPatch).length > 0) {{
                try {{
                    const res = await fetch('/api/firm/settings', {{
                        method: 'PATCH',
                        headers: {{ 'Content-Type': 'application/json' }},
                        body: JSON.stringify({{ settings: backendPatch }})
                    }});
                    if (!res.ok) {{
                        const err = await res.json().catch(() => ({{}}));
                        showToast(err.detail || 'Validation error saving backend settings', 'error');
                        return;
                    }}
                    showToast('Settings saved to firm config', 'success');
                    return;
                }} catch (_) {{}}
            }}
            showToast('Settings saved locally', 'success');
        }}

        async function resetSettings() {{
            currentSettings = Object.assign({}, defaultSettings);
            localStorage.removeItem('pipeline_settings_' + moduleId);
            const defaultPatch = {{}};
            Object.keys(defaultSettings).forEach(key => {{
                if (!isReadonlyKey(key) && KEY_TO_BACKEND[key]) {{
                    defaultPatch[KEY_TO_BACKEND[key]] = extractSettingValue(defaultSettings[key]);
                }}
            }});
            if (Object.keys(defaultPatch).length > 0) {{
                try {{
                    await fetch('/api/firm/settings', {{
                        method: 'PATCH',
                        headers: {{ 'Content-Type': 'application/json' }},
                        body: JSON.stringify({{ settings: defaultPatch }})
                    }});
                }} catch (_) {{}}
            }}
            renderSettings();
            showToast('Settings reset to defaults', 'warning');
        }}

        async function hydrateDetailOutputs() {{
            try {{
                const [cfgRes, regRes, schRes, ksRes, dbRes] = await Promise.all([
                    fetch('/api/firm/config'),
                    fetch('/api/firm/regime'),
                    fetch('/api/firm/scheduler'),
                    fetch('/api/firm/killswitch'),
                    fetch('/api/firm/db-stats')
                ]);
                const cfg = cfgRes.ok ? await cfgRes.json() : null;
                const reg = regRes.ok ? await regRes.json() : null;
                const sch = schRes.ok ? await schRes.json() : null;
                const ks = ksRes.ok ? await ksRes.json() : null;
                const db = dbRes.ok ? await dbRes.json() : null;
                const tables = (db && db.tables) || {{}};
                const updates = {{}};
                const badge = document.getElementById('moduleStatusBadge');
                if (moduleId === 'execution' && cfg) {{
                    const allowed = Boolean(cfg.can_execute && cfg.can_execute.allowed);
                    if (badge) {{
                        badge.className = 'status-badge ' + (allowed ? 'idle' : 'blocked');
                        badge.textContent = allowed ? 'Paper Ready' : 'Blocked';
                    }}
                    const blockersSec = document.getElementById('blockersSection');
                    if (blockersSec && allowed) {{
                        blockersSec.style.display = 'none';
                    }}
                    currentSettings.trading_mode = cfg.trading_mode || 'paper';
                    currentSettings.allow_live_auto_execute = Boolean(cfg.allow_live_auto_execute);
                    currentSettings.min_paper_days = cfg.min_paper_days ?? 60;
                    currentSettings.require_positive_ablation = Boolean(cfg.require_positive_ablation);
                    renderSettings();
                }} else if (moduleId === 'reflection') {{
                    if (reg && reg.label) updates['Current Regime'] = reg.label;
                    if ('lessons' in tables) updates['Lessons Injected'] = String(tables.lessons);
                    if ('ablation_snapshots' in tables) updates['Ablation Summary'] = tables.ablation_snapshots + ' snapshots';
                }} else if (moduleId === 'monitoring') {{
                    if ('positions' in tables) {{
                        updates['Positions Synced'] = String(tables.positions);
                        updates['Open Positions'] = String(tables.positions);
                    }}
                    if (ks) updates['Kill Switch Active'] = (ks.new_buy_blocked || ks.triggered || ks.blocked) ? 'Yes' : 'No';
                }} else if (moduleId === 'planning' && sch) {{
                    updates['Scheduler Status'] = sch.running ? 'Running' : (sch.enabled ? 'Stopped' : 'Disabled');
                    if (badge) {{
                        badge.className = 'status-badge ' + (sch.running ? 'running' : 'idle');
                        badge.textContent = sch.running ? 'Running' : 'Idle';
                    }}
                }}
                document.querySelectorAll('#outputsGrid .output-item').forEach(item => {{
                    const lbl = item.querySelector('.output-label');
                    const valEl = item.querySelector('.output-value');
                    if (lbl && valEl && lbl.textContent in updates) {{
                        valEl.textContent = updates[lbl.textContent];
                        valEl.classList.remove('empty');
                    }}
                }});
            }} catch (_) {{}}
        }}

        async function runStageAction(action) {{
            try {{
                if (action === 'screen') {{
                    showToast('Running universe screen…', 'info');
                    const res = await fetch('/api/firm/screen?top_n=' + encodeURIComponent(currentSettings.top_n || 5));
                    if (!res.ok) throw new Error('Screen failed');
                    const data = await res.json();
                    const cands = data.candidates || [];
                    const updates = {{
                        'Last Run': new Date().toLocaleTimeString(),
                        'Candidates Found': String(data.passing_count ?? cands.length),
                        'Top Ticker': cands[0] ? cands[0].ticker + ' (' + cands[0].score + ')' : '—'
                    }};
                    document.querySelectorAll('#outputsGrid .output-item').forEach(item => {{
                        const lbl = item.querySelector('.output-label');
                        const valEl = item.querySelector('.output-value');
                        if (lbl && valEl && lbl.textContent in updates) {{
                            valEl.textContent = updates[lbl.textContent];
                            valEl.classList.remove('empty');
                        }}
                    }});
                    showToast('Screened ' + (data.total_screened ?? cands.length) + ' symbols', 'success');
                }} else if (action === 'sync') {{
                    showToast('Syncing paper positions…', 'info');
                    const res = await fetch('/api/firm/sync', {{ method: 'POST' }});
                    if (!res.ok) throw new Error('Sync failed');
                    await hydrateDetailOutputs();
                    showToast('Positions synced', 'success');
                }} else if (action === 'review') {{
                    showToast('Running regime review…', 'info');
                    const res = await fetch('/api/firm/review', {{ method: 'POST' }});
                    if (!res.ok) throw new Error('Regime review failed');
                    const data = await res.json();
                    await hydrateDetailOutputs();
                    showToast('Regime ' + (data.regime || '').toUpperCase() + ' · ' + (data.lessons_injected ?? 0) + ' item(s) recorded', 'success');
                }} else if (action === 'scheduler_start' || action === 'scheduler_stop') {{
                    const ep = action === 'scheduler_start' ? '/api/firm/scheduler/start' : '/api/firm/scheduler/stop';
                    const res = await fetch(ep, {{ method: 'POST' }});
                    if (!res.ok) throw new Error('Scheduler call failed');
                    await hydrateDetailOutputs();
                    showToast(action === 'scheduler_start' ? 'Scheduler start requested' : 'Scheduler stopped', 'success');
                }}
            }} catch (e) {{
                showToast(e.message || 'Action failed', 'error');
            }}
        }}

        function showToast(message, type = 'info') {{
            const container = document.getElementById('toastContainer');
            const toast = document.createElement('div');
            toast.className = 'toast ' + type;
            const iconSvg = type === 'success' ? '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg>' :
                             type === 'error' ? '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><circle cx="12" cy="12" r="10"></circle><line x1="15" y1="9" x2="9" y2="15"></line><line x1="9" y1="9" x2="15" y2="15"></line></svg>' :
                             type === 'warning' ? '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path><line x1="12" y1="9" x2="12" y2="13"></line><line x1="12" y1="17" x2="12.01" y2="17"></line></svg>' :
                             '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line></svg>';
            toast.innerHTML = '<span class="toast-icon">' + iconSvg + '</span><span>' + message + '</span>';
            container.appendChild(toast);
            setTimeout(() => {{ toast.style.animation = 'toast-out 0.3s ease-in forwards'; setTimeout(() => toast.remove(), 300); }}, 3500);
        }}

        // Auto-save on change (debounced)
        let saveTimer;
        document.addEventListener('change', (e) => {{
            if (e.target.id && e.target.id.startsWith('setting_') && !e.target.disabled) {{
                clearTimeout(saveTimer);
                saveTimer = setTimeout(saveSettings, 800);
            }}
        }});

        loadSettings();
    </script>
</body>
</html>'''

# ============================================================================
# MODULE CONFIGURATIONS
# ============================================================================
module_configs = [
    {
        'id': 'discovery', 'name': 'Discovery',
        'icon': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg>',
        'desc': 'Technical screening (RSI, ADX, volume ratio) across watchlist or market universe to surface top candidates for analysis.',
        'route': '/pipeline/discovery', 'backend_module': 'firm/universe/screener.py',
        'status': 'idle', 'status_class': 'idle', 'status_label': 'Idle',
        'settings': {
            'top_n': {'type': 'number', 'label': 'Top N Candidates', 'hint': 'Number of tickers to queue for analysis (1-50)', 'min': 1, 'max': 50, 'value': 5},
            'universe_mode': {'type': 'select', 'label': 'Universe Mode', 'hint': 'Watchlist = curated ~50 tickers; Market = full screener', 'options': ['watchlist', 'market'], 'value': 'watchlist'},
            'market_screener_max': {'type': 'number', 'label': 'Market Screener Max', 'hint': 'Max tickers to scan in market mode (10-200)', 'min': 10, 'max': 200, 'step': 10, 'value': 200},
            'adx_min': {'type': 'number', 'label': 'ADX Minimum', 'hint': 'Trend strength filter — higher = stronger trends (10-50)', 'min': 10, 'max': 50, 'step': 1, 'value': 20},
            'rsi_low': {'type': 'number', 'label': 'RSI Low Threshold', 'hint': 'Oversold level for mean reversion (10-40)', 'min': 10, 'max': 40, 'step': 1, 'value': 30},
            'rsi_high': {'type': 'number', 'label': 'RSI High Threshold', 'hint': 'Overbought level for mean reversion (60-90)', 'min': 60, 'max': 90, 'step': 1, 'value': 70},
            'volume_ratio_min': {'type': 'number', 'label': 'Volume Ratio Min', 'hint': 'Current vs average volume multiplier (0.5-5)', 'min': 0.5, 'max': 5, 'step': 0.1, 'value': 1.2},
        },
        'outputs': [
            {'label': 'Last Run', 'key': 'last_run', 'empty': True},
            {'label': 'Candidates Found', 'key': 'candidates_found', 'value': 0},
            {'label': 'Queue Length', 'key': 'queue_length', 'value': 0},
            {'label': 'Top Ticker', 'key': 'top_ticker', 'empty': True},
        ],
        'blockers': [], 'decisions': []
    },
    {
        'id': 'analysis', 'name': 'Analysis',
        'icon': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 3 3h4a3 3 0 0 0 3-3V5a3 3 0 0 0-3-3h-4z"></path><path d="M8 14h8"></path><path d="M8 18h8"></path><path d="M8 10h8"></path></svg>',
        'desc': 'Multi-agent LLM debate: Fundamentals, Sentiment, Technicals, News → Bull/Bear → Research Manager → Trader → Risk Team.',
        'route': '/pipeline/analysis', 'backend_module': 'tradingagents/graph/trading_graph.py',
        'status': 'idle', 'status_class': 'idle', 'status_label': 'Idle',
        'settings': {
            'analysts': {'type': 'textarea', 'label': 'Active Analysts (one per line)', 'hint': 'Available: market, bull, bear, research, fundamentals, sentiment, technicals, news', 'value': 'market\nbull\nbear\nresearch'},
            'debate_rounds': {'type': 'number', 'label': 'Debate Rounds', 'hint': 'Number of bull/bear argument cycles (1-10)', 'min': 1, 'max': 10, 'value': 3},
            'temperature': {'type': 'number', 'label': 'LLM Temperature', 'hint': 'Lower = more deterministic (0-1)', 'min': 0, 'max': 1, 'step': 0.1, 'value': 0.3},
            'max_tokens': {'type': 'number', 'label': 'Max Tokens per Agent', 'hint': 'Token budget for each agent response (1000-8000)', 'min': 1000, 'max': 8000, 'step': 500, 'value': 4000},
        },
        'outputs': [
            {'label': 'Last Run', 'key': 'last_run', 'empty': True},
            {'label': 'Consensus', 'key': 'consensus', 'empty': True},
            {'label': 'Confidence', 'key': 'confidence', 'empty': True},
            {'label': 'Report Path', 'key': 'report_path', 'empty': True},
        ],
        'blockers': [], 'decisions': []
    },
    {
        'id': 'fusion', 'name': 'Fusion',
        'icon': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M8 4v16"></path><path d="M16 4v16"></path><path d="M12 4v16"></path><path d="M4 12h16"></path><path d="M4 16h16"></path><path d="M4 8h16"></path></svg>',
        'desc': 'Hybrid scoring combining quant gate (technical validation) + LLM gate (rating parsing) with configurable thresholds.',
        'route': '/pipeline/fusion', 'backend_module': 'firm/signals/fusion.py',
        'status': 'idle', 'status_class': 'idle', 'status_label': 'Idle',
        'settings': {
            'fusion_entry_threshold': {'type': 'number', 'label': 'Fusion Entry Threshold', 'hint': 'Minimum combined score to pass (0-1)', 'min': 0, 'max': 1, 'step': 0.05, 'value': 0.5},
            'quant_min_score': {'type': 'number', 'label': 'Quant Min Score', 'hint': 'Minimum technical score (0-100)', 'min': 0, 'max': 100, 'value': 60},
            'llm_high_confidence': {'type': 'number', 'label': 'LLM High Confidence', 'hint': 'Threshold for high-confidence LLM rating (0-1)', 'min': 0, 'max': 1, 'step': 0.05, 'value': 0.7},
            'regime_filter': {'type': 'checkbox', 'label': 'Regime Filter', 'hint': 'Block longs in bear regime', 'checked': True},
        },
        'outputs': [
            {'label': 'Last Run', 'key': 'last_run', 'empty': True},
            {'label': 'Fused Score', 'key': 'fused_score', 'empty': True},
            {'label': 'Fused Pass', 'key': 'fused_pass', 'value': False},
            {'label': 'Quant Score', 'key': 'quant_score', 'empty': True},
            {'label': 'LLM Rating', 'key': 'llm_rating', 'empty': True},
        ],
        'blockers': [], 'decisions': []
    },
    {
        'id': 'execution', 'name': 'Execution',
        'icon': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="22" y1="2" x2="11" y2="13"></line><polygon points="22 2 15 22 11 13 2 9 22 2"></polygon></svg>',
        'desc': 'ATR-based position sizing, paper/live order routing via Alpaca, guardrails: paper days ≥60, ablation positive, kill-switch clear.',
        'route': '/pipeline/execution', 'backend_module': 'firm/execution/alpaca.py',
        'status': 'blocked', 'status_class': 'blocked', 'status_label': 'Blocked',
        'settings': {
            'trading_mode': {'type': 'select', 'label': 'Trading Mode (env-locked)', 'hint': 'Set via FIRM_TRADING_MODE in .env — paper-only safety guardrail', 'options': ['paper', 'live'], 'value': 'paper', 'readonly': True},
            'allow_live_auto_execute': {'type': 'checkbox', 'label': 'Allow Live Auto-Execute (env-locked)', 'hint': 'Set via FIRM_ALLOW_LIVE_AUTO_EXECUTE in .env — never editable from browser', 'checked': False, 'readonly': True},
            'min_paper_days': {'type': 'number', 'label': 'Min Paper Trading Days (env-locked)', 'hint': 'Set via FIRM_MIN_PAPER_DAYS in .env (default 60)', 'min': 0, 'max': 365, 'value': 60, 'readonly': True},
            'require_positive_ablation': {'type': 'checkbox', 'label': 'Require Positive Ablation (env-locked)', 'hint': 'Set via FIRM_REQUIRE_POSITIVE_ABLATION in .env', 'checked': True, 'readonly': True},
            'risk_per_trade': {'type': 'number', 'label': 'Risk Per Trade', 'hint': 'Fraction of equity at risk per position (0.1%-5%)', 'min': 0.001, 'max': 0.05, 'step': 0.001, 'value': 0.012},
            'max_position_pct': {'type': 'number', 'label': 'Max Position %', 'hint': 'Max single position as % of equity (1%-20%)', 'min': 0.01, 'max': 0.2, 'step': 0.005, 'value': 0.05},
            'max_positions': {'type': 'number', 'label': 'Max Positions', 'hint': 'Portfolio position cap (1-50)', 'min': 1, 'max': 50, 'value': 15},
        },
        'outputs': [
            {'label': 'Last Order', 'key': 'last_order', 'empty': True},
            {'label': 'Fill Price', 'key': 'fill_price', 'empty': True},
            {'label': 'Quantity', 'key': 'qty', 'empty': True},
            {'label': 'Order ID', 'key': 'order_id', 'empty': True},
        ],
        'blockers': [
            {'title': 'Insufficient Paper Days', 'desc': 'Paper trading days <strong>0 < 60</strong> required for auto-execute. Current track record is 0 days.', 'code': 'insufficient_paper_days'},
            {'title': 'Live Auto-Execute Disabled', 'desc': 'FIRM_ALLOW_LIVE_AUTO_EXECUTE=false in .env. Master switch must be enabled for any live orders.', 'code': 'live_mode_not_allowed'},
            {'title': 'Positive Ablation Required', 'desc': 'Quant gate must outperform LLM gate in ablation review before execution is permitted.', 'code': 'ablation_required'},
        ],
        'decisions': [
            {'title': 'Override Paper Days for Demo', 'desc': 'Set FIRM_MIN_PAPER_DAYS=0 in .env to bypass the 60-day requirement for testing.', 'code': 'override_paper_days', 'type': 'toggle'},
            {'title': 'Enable Live Auto-Execute', 'desc': 'Set FIRM_ALLOW_LIVE_AUTO_EXECUTE=true and confirm all safety gates. Requires explicit confirmation.', 'code': 'enable_live', 'type': 'danger'},
        ]
    },
    {
        'id': 'monitoring', 'name': 'Monitoring',
        'icon': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline></svg>',
        'desc': 'Position sync with Alpaca, real-time P&L tracking, sector limit enforcement, kill-switch monitoring (3% daily loss).',
        'route': '/pipeline/monitoring', 'backend_module': 'firm/portfolio/sync.py',
        'status': 'idle', 'status_class': 'idle', 'status_label': 'Idle',
        'settings': {
            'sync_frequency': {'type': 'number', 'label': 'Sync Frequency (seconds)', 'hint': 'How often to sync positions from Alpaca (10-300)', 'min': 10, 'max': 300, 'step': 10, 'value': 60},
            'sector_limit': {'type': 'number', 'label': 'Sector Limit', 'hint': 'Max positions per GICS sector (1-10)', 'min': 1, 'max': 10, 'value': 3},
            'daily_loss_limit_pct': {'type': 'number', 'label': 'Daily Loss Limit %', 'hint': 'Kill-switch triggers at this portfolio drawdown (1%-10%)', 'min': 0.01, 'max': 0.1, 'step': 0.005, 'value': 0.03},
            'position_alert_threshold': {'type': 'number', 'label': 'Position Alert Threshold', 'hint': 'Alert when position moves this % from entry (2%-50%)', 'min': 0.02, 'max': 0.5, 'step': 0.01, 'value': 0.1},
        },
        'outputs': [
            {'label': 'Positions Synced', 'key': 'positions_synced', 'value': 0},
            {'label': 'Open Positions', 'key': 'open_positions', 'value': 0},
            {'label': 'Kill Switch Active', 'key': 'kill_switch_active', 'value': False},
            {'label': 'Daily P&L', 'key': 'daily_pnl', 'empty': True},
        ],
        'blockers': [], 'decisions': []
    },
    {
        'id': 'reflection', 'name': 'Reflection',
        'icon': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="1 4 1 10 7 10"></polyline><polyline points="23 20 23 14 17 14"></polyline><path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"></path></svg>',
        'desc': 'End-of-day regime review, ablation tracking (quant vs LLM performance), lesson injection into memory for next cycle.',
        'route': '/pipeline/reflection', 'backend_module': 'firm/learning/reviewer.py',
        'status': 'idle', 'status_class': 'idle', 'status_label': 'Idle',
        'settings': {
            'review_schedule': {'type': 'text', 'label': 'Review Schedule (ET)', 'hint': 'Time for daily review (e.g., 16:00)', 'value': '16:00'},
            'ablation_window_days': {'type': 'number', 'label': 'Ablation Window (days)', 'hint': 'Lookback window for quant vs LLM comparison (1-30)', 'min': 1, 'max': 30, 'value': 7},
            'lesson_retention_days': {'type': 'number', 'label': 'Lesson Retention (days)', 'hint': 'How long to keep injected lessons in memory (7-365)', 'min': 7, 'max': 365, 'value': 90},
        },
        'outputs': [
            {'label': 'Last Review', 'key': 'last_review', 'empty': True},
            {'label': 'Current Regime', 'key': 'regime', 'value': 'bear'},
            {'label': 'Lessons Injected', 'key': 'lessons_injected', 'value': 0},
            {'label': 'Ablation Summary', 'key': 'ablation_summary', 'empty': True},
        ],
        'blockers': [], 'decisions': []
    },
    {
        'id': 'planning', 'name': 'Planning',
        'icon': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect><line x1="16" y1="2" x2="16" y2="6"></line><line x1="8" y1="2" x2="8" y2="6"></line><line x1="3" y1="10" x2="21" y2="10"></line></svg>',
        'desc': 'Scheduler jobs (pre-market 9AM, midday 12PM, close 4PM), notification routing (Discord/email), next cycle queue preparation.',
        'route': '/pipeline/planning', 'backend_module': 'firm/ops/scheduler.py',
        'status': 'idle', 'status_class': 'idle', 'status_label': 'Idle',
        'settings': {
            'scheduler_enabled': {'type': 'checkbox', 'label': 'Scheduler Enabled (env-locked)', 'hint': 'Set via FIRM_SCHEDULER_ENABLED in .env or use Start/Stop Scheduler action', 'checked': False, 'readonly': True},
            'pre_market_time': {'type': 'text', 'label': 'Pre-Market Time (ET)', 'hint': 'Screen universe → queue candidates', 'value': '09:00'},
            'midday_time': {'type': 'text', 'label': 'Midday Time (ET)', 'hint': 'Sync positions, check kill switch', 'value': '12:00'},
            'close_time': {'type': 'text', 'label': 'Close Time (ET)', 'hint': 'Regime review, inject lessons', 'value': '16:00'},
            'discord_notifications': {'type': 'checkbox', 'label': 'Discord Notifications', 'hint': 'Send alerts to configured webhook', 'checked': True},
            'email_notifications': {'type': 'checkbox', 'label': 'Email Notifications', 'hint': 'Send alerts via SMTP', 'checked': False},
        },
        'outputs': [
            {'label': 'Next Job', 'key': 'next_job', 'value': 'pre_market'},
            {'label': 'Jobs Registered', 'key': 'jobs_registered', 'value': 3},
            {'label': 'Queue Prepared', 'key': 'queue_prepared', 'value': False},
            {'label': 'Scheduler Status', 'key': 'scheduler_status', 'value': 'Disabled'},
        ],
        'blockers': [
            {'title': 'Scheduler Disabled', 'desc': 'No automated runs will execute until scheduler is enabled in settings.', 'code': 'scheduler_disabled'},
        ],
        'decisions': [
            {'title': 'Enable Scheduler', 'desc': 'Toggle scheduler_enabled to start automated daily loop (pre-market → midday → close).', 'code': 'enable_scheduler', 'type': 'primary'},
        ]
    }
]

detail_dir = _STATIC / "pipeline"
detail_dir.mkdir(parents=True, exist_ok=True)

for cfg in module_configs:
    # Build settings HTML
    settings_html_parts = []
    for key, s in cfg['settings'].items():
        default_val = s.get('value', s.get('checked', s.get('min', '')))
        disabled_attr = ' disabled' if s.get('readonly') else ''
        if s['type'] == 'select':
            options_html = ''.join(f'<option value="{opt}"{" selected" if opt == default_val else ""}>{opt}</option>' for opt in s['options'])
            settings_html_parts.append('''
                <div class="setting-group">
                    <div class="setting-label">
                        <span class="setting-name">{label}</span>
                        <span class="setting-hint">{hint}</span>
                    </div>
                    <select id="setting_{key}" class="input-row" style="width:100%;max-width:360px;"{disabled_attr}>{options_html}</select>
                </div>'''.format(key=key, label=s['label'], hint=s['hint'], options_html=options_html, disabled_attr=disabled_attr))
        elif s['type'] == 'checkbox':
            checked = ' checked' if s.get('checked', False) else ''
            settings_html_parts.append('''
                <div class="setting-group">
                    <div class="setting-label">
                        <span class="setting-name">{label}</span>
                        <span class="setting-hint">{hint}</span>
                    </div>
                    <label class="toggle"><input type="checkbox" id="setting_{key}"{checked}{disabled_attr}><span class="toggle-slider"></span></label>
                </div>'''.format(key=key, label=s['label'], hint=s['hint'], checked=checked, disabled_attr=disabled_attr))
        elif s['type'] == 'textarea':
            settings_html_parts.append('''
                <div class="setting-group">
                    <div class="setting-label">
                        <span class="setting-name">{label}</span>
                        <span class="setting-hint">{hint}</span>
                    </div>
                    <textarea id="setting_{key}" class="input-row" rows="5"{disabled_attr}>{value}</textarea>
                </div>'''.format(key=key, label=s['label'], hint=s['hint'], value=default_val, disabled_attr=disabled_attr))
        else:  # number or text
            step = f' step="{s.get("step", 1)}"' if s.get('step') else ''
            min_attr = f' min="{s.get("min", "")}"' if 'min' in s else ''
            max_attr = f' max="{s.get("max", "")}"' if 'max' in s else ''
            input_type = 'number' if s['type'] == 'number' else 'text'
            settings_html_parts.append('''
                <div class="setting-group">
                    <div class="setting-label">
                        <span class="setting-name">{label}</span>
                        <span class="setting-hint">{hint}</span>
                    </div>
                    <input type="{input_type}" id="setting_{key}" value="{value}"{min_attr}{max_attr}{step}{disabled_attr} class="input-row">
                </div>'''.format(key=key, label=s['label'], hint=s['hint'], value=default_val, input_type=input_type, min_attr=min_attr, max_attr=max_attr, step=step, disabled_attr=disabled_attr))

    settings_html = ''.join(settings_html_parts)

    # Build outputs HTML
    outputs_html_parts = []
    for out in cfg['outputs']:
        if out.get('empty'):
            outputs_html_parts.append('''
                <div class="output-item">
                    <div class="output-label">{label}</div>
                    <div class="output-value empty">—</div>
                </div>'''.format(label=out['label']))
        else:
            val = out.get('value', '—')
            if isinstance(val, bool):
                val = 'Yes' if val else 'No'
                val_class = 'success' if val == 'Yes' else 'empty'
            else:
                val_class = ''
            outputs_html_parts.append('''
                <div class="output-item">
                    <div class="output-label">{label}</div>
                    <div class="output-value {val_class}">{value}</div>
                </div>'''.format(label=out['label'], value=val, val_class=val_class))
    outputs_html = ''.join(outputs_html_parts)

    action_map = {
        'discovery': '<div class="btn-row"><button class="btn btn-secondary" onclick="runStageAction(\'screen\')">Run Live Screen</button><a href="/firm" class="btn btn-secondary" style="text-decoration:none;">Open Screener Table</a></div>',
        'analysis': '<div class="btn-row"><a href="/" class="btn btn-primary" style="text-decoration:none;">Launch Research Run</a></div>',
        'fusion': '<div class="btn-row"><a href="/firm" class="btn btn-secondary" style="text-decoration:none;">Inspect Fused Signals</a></div>',
        'execution': '<div class="btn-row"><a href="/firm" class="btn btn-secondary" style="text-decoration:none;">Open Paper Execution</a></div>',
        'monitoring': '<div class="btn-row"><button class="btn btn-secondary" onclick="runStageAction(\'sync\')">Sync Positions Now</button><a href="/firm" class="btn btn-secondary" style="text-decoration:none;">View Portfolio</a></div>',
        'reflection': '<div class="btn-row"><button class="btn btn-secondary" onclick="runStageAction(\'review\')">Run Regime Review</button><a href="/firm" class="btn btn-secondary" style="text-decoration:none;">View Lessons</a></div>',
        'planning': '<div class="btn-row"><button class="btn btn-secondary" onclick="runStageAction(\'scheduler_start\')">Start Scheduler</button><button class="btn btn-secondary" onclick="runStageAction(\'scheduler_stop\')">Stop Scheduler</button></div>',
    }
    action_html = action_map.get(cfg['id'], '')

    # Build blockers HTML
    blockers_html = ''
    if cfg['blockers']:
        blockers_items = ''.join('''
            <div class="blocker-item">
                <span class="item-dot"></span>
                <div class="item-content">
                    <div class="item-title">{title} <code class="item-code">{code}</code></div>
                    <div class="item-desc">{desc}</div>
                </div>
            </div>'''.format(title=b['title'], desc=b['desc'], code=b['code']) for b in cfg['blockers'])
        blockers_html = '''
        <section class="section" id="blockersSection">
            <div class="panel" style="border-color: rgba(239,68,68,0.3);">
                <h2 class="panel-title"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg> Blockers ({count})</h2>
                <div class="blocker-list">{items}</div>
            </div>
        </section>'''.format(count=len(cfg['blockers']), items=blockers_items)

    # Build decisions HTML
    decisions_html = ''
    if cfg['decisions']:
        decisions_items = ''.join('''
            <div class="decision-item">
                <span class="item-dot"></span>
                <div class="item-content">
                    <div class="item-title">{title} <code class="item-code">{code}</code></div>
                    <div class="item-desc">{desc}</div>
                </div>
            </div>'''.format(title=d['title'], desc=d['desc'], code=d['code']) for d in cfg['decisions'])
        decisions_html = '''
        <section class="section">
            <div class="panel" style="border-color: rgba(245,158,11,0.3);">
                <h2 class="panel-title"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path><line x1="12" y1="9" x2="12" y2="13"></line><line x1="12" y1="17" x2="12.01" y2="17"></line></svg> Decision Points ({count})</h2>
                <div class="decision-list">{items}</div>
            </div>
        </section>'''.format(count=len(cfg['decisions']), items=decisions_items)

    # Render detail page — template is .format()-style ({{ }} escapes), so collapse
    # double braces first, then substitute single-brace placeholders.
    page_html = detail_template.replace('{{', '{').replace('}}', '}').replace('{id}', cfg['id']).replace('{name}', cfg['name']).replace('{icon}', cfg['icon']).replace('{desc}', cfg['desc']).replace('{route}', cfg['route']).replace('{backend_module}', cfg['backend_module']).replace('{status}', cfg['status']).replace('{status_class}', cfg['status_class']).replace('{status_label}', cfg['status_label']).replace('{settings_html}', settings_html).replace('{outputs_html}', outputs_html).replace('{action_html}', action_html).replace('{blockers_html}', blockers_html).replace('{decisions_html}', decisions_html).replace('{settings_json}', json.dumps(cfg['settings']))

    with open(detail_dir / f"{cfg['id']}.html", "w", encoding="utf-8") as f:
        f.write(page_html)

print(f"Created {len(module_configs)} detail pages in {detail_dir}")
print("All pages generated successfully!")
