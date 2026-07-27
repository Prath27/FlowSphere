# 🎨 UrbanPulse: Enterprise Intelligent Traffic Operations Center UI Design System

> **Design System Specification Document**  
> **Visual Direction**: Dark-First Glassmorphic Intelligent Transportation Systems (ITS) Control Room  
> **Typography System**: `Outfit` Google Font Family  
> **Target Devices**: High-Resolution Desktop Wall Displays, Laptops, Tablets  

---

## 🎨 1. Centralized CSS Design Tokens (`:root`)

The UI is governed by a centralized design token system defining colors, surfaces, typography, shadows, and border radii:

```css
:root {
  /* Color Palette - Deep Navy Control Room Dark Theme */
  --bg-base: #060810;             /* Base canvas background */
  --bg-surface: #0b0f19;          /* Secondary surface */
  --bg-card: rgba(17, 24, 39, 0.85);/* Glassmorphic card surface */
  --bg-card-hover: rgba(30, 41, 59, 0.90);
  --border-color: rgba(255, 255, 255, 0.08);
  --border-color-glow: rgba(56, 189, 248, 0.30);

  /* Typography Colors */
  --text-main: #f8fafc;
  --text-muted: #94a3b8;
  --text-dim: #64748b;

  /* Semantic Accent Colors */
  --accent-green: #10b981;        /* Normal traffic flow / Safe status */
  --accent-yellow: #f59e0b;       /* Moderate traffic / Warning */
  --accent-orange: #f97316;       /* High congestion */
  --accent-red: #ef4444;          /* Critical congestion / Severe incident */
  --accent-cyan: #06b6d4;         /* Primary data highlight */
  --accent-blue: #3b82f6;         /* Secondary navigation & routing */
  --accent-purple: #8b5cf6;       /* AI Insights & ML Forecasts */

  /* Shadows & Elevation */
  --shadow-sm: 0 2px 4px rgba(0, 0, 0, 0.4);
  --shadow-md: 0 4px 12px rgba(0, 0, 0, 0.5);
  --shadow-lg: 0 10px 25px rgba(0, 0, 0, 0.7);
  --shadow-glow-cyan: 0 0 15px rgba(6, 182, 212, 0.25);
  --shadow-glow-green: 0 0 15px rgba(16, 185, 129, 0.25);

  /* Layout Spacing & Radii */
  --radius-sm: 6px;
  --radius-md: 10px;
  --radius-lg: 16px;
  --radius-full: 9999px;

  /* Transitions */
  --transition-fast: 150ms cubic-bezier(0.4, 0, 0.2, 1);
  --transition-normal: 250ms cubic-bezier(0.4, 0, 0.2, 1);
}
```

---

## 📐 2. Semantic Color Mapping Rules

Colors are strictly used for semantic data visualization:

| Traffic Condition / Severity | Visual Color Token | Hex Code | Usage Context |
|---|---|---|---|
| **Normal Flow / Safe** | `--accent-green` | `#10b981` | Speed ratio $\ge 0.85$, Safe departure status, System OK badge |
| **Moderate Congestion** | `--accent-yellow` | `#f59e0b` | Speed ratio $0.55 - 0.84$, Moderate delay warning |
| **High Congestion** | `--accent-orange` | `#f97316` | Speed ratio $0.35 - 0.54$, Heavy queue building alert |
| **Critical / Incident** | `--accent-red` | `#ef4444` | Speed ratio $< 0.35$, Accidents, Sudden speed collapse, Critical alert |
| **Information / System** | `--accent-cyan` | `#06b6d4` | Monitored corridor highlights, OSRM routing metrics |
| **AI / Machine Learning** | `--accent-purple` | `#8b5cf6` | SHAP feature attributions, $t+30\text{m}$ predictions |

---

## 📱 3. Responsive Layout Grid System

The UI uses a CSS Grid and Flexbox system supporting multi-column control room configurations:

```text
+---------------------------------------------------------------------------------------------------+
| TOP NAVIGATION BAR (Logo, Operational Status Pulse, Ingestion Rate, Timestamp, Profile)           |
+---------------------------------------------------------------------------------------------------+
| EXECUTIVE KPI GRID (8 Cards: Corridors, Speed, Index, Volume, Predicted Speed, DQ Score, etc.)    |
+---------------------------------------------+-----------------------------------------------------+
|                                             | REAL-TIME INCIDENT FEED DRAWER                      |
|                                             | (Live events with severity badges)                  |
| MAIN TRAFFIC INTELLIGENCE MAP (65% Width)   +-----------------------------------------------------+
| (Dark Theme Leaflet + OSRM Polyline + 3D)   | AI TRAFFIC INTELLIGENCE & SHAP EXPLANATION PANEL    |
|                                             | (Grounded NLP insights & feature attributions)      |
+---------------------------------------------+-----------------------------------------------------+
| ZONE RANKINGS (Top 5 Congested vs Fastest) | HISTORICAL ANALYTICS & INTERACTIVE CHART TRENDS     |
+---------------------------------------------+-----------------------------------------------------+
```

---

## ⚡ 4. Component States & Micro-Interactions

1. **Default State**: Subdued glassmorphic dark surface (`rgba(17, 24, 39, 0.85)`) with crisp borders (`rgba(255, 255, 255, 0.08)`).
2. **Hover State**: Elevates card with cyan/green border glow (`var(--shadow-glow-cyan)`) and smooth transform translation (`translateY(-2px)`).
3. **Active/Selected State**: Highlighted border with dynamic status color badges.
4. **Loading Skeleton State**: Pulsing gray shimmer animation (`@keyframes skeleton-shimmer`).
5. **Toast Notifications**: Floating bottom-right alert toasts with auto-dismiss progress indicators.
