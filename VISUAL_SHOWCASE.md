# 🎨 Sentinel IDP - Visual Showcase

## Premium Forensic UI - Design Walkthrough

---

## 🌙 Color Palette

### Background Layers (Soft Night Darkness)
```
Deep Night 950:  #050f1d  ████  Base darkness
Deep Night 900:  #050f1d  ████  Background
Deep Night 800:  #08172a  ████  Panel base
Deep Night 700:  #0a1d33  ████  Panel borders
Deep Night 600:  #0f2847  ████  Hover states
Deep Night 500:  #1a4b91  ████  Active states
```

### Decision Colors (Muted & Sophisticated)
```
ACCEPT:
  Glow:  #34d399  ████  Soft emerald highlight
  Base:  #10b981  ████  Primary green
  Dim:   #065f46  ████  Background tint

REVIEW:
  Glow:  #fbbf24  ████  Warm amber highlight
  Base:  #f59e0b  ████  Primary orange
  Dim:   #78350f  ████  Background tint

REJECT:
  Glow:  #ef4444  ████  Deep crimson highlight
  Base:  #dc2626  ████  Primary red
  Dim:   #7f1d1d  ████  Background tint
```

### Text Hierarchy
```
Primary:    #e8edf5  ████  Main headings
Secondary:  #7593bd  ████  Subtext
Dim:        #476fa7  ████  Metadata
Muted:      #1a4b91  ████  Disabled states
```

---

## 🎭 Component Breakdown

### Header
```
┌─────────────────────────────────────────────────┐
│ │ Sentinel IDP                                  │
│ │ Forensic validation of LLM extractions        │
└─────────────────────────────────────────────────┘
 └─ Thin accent line (gradient from night-400 to night-600)
```

**Typography:**
- Title: 4xl, font-light, tracking-tight
- Subtitle: lg, font-light, text-night-400

---

### Inspection Panel (Left)

```
╔═══════════════════════════════════════════╗
║  Document Inspection          Load sample ║
║                                           ║
║  OCR Ground Truth                         ║
║  ┌─────────────────────────────────────┐ ║
║  │ [Monospace text area]               │ ║
║  │ Premium input with soft focus ring  │ ║
║  └─────────────────────────────────────┘ ║
║  The source of truth - what scanner read  ║
║                                           ║
║  Extracted Fields     JSON format         ║
║  ┌─────────────────────────────────────┐ ║
║  │ {                                   │ ║
║  │   "field_name": "value"            │ ║
║  │ }                                   │ ║
║  └─────────────────────────────────────┘ ║
║  What the LLM claims to have extracted    ║
║                                           ║
║  ┌─────────────────────────────────────┐ ║
║  │      Run Verification               │ ║
║  └─────────────────────────────────────┘ ║
╚═══════════════════════════════════════════╝
```

**Features:**
- Glass morphism: `bg-night-800/40 backdrop-blur-xl`
- Inputs: `premium-input` class (soft focus rings)
- Button: Gradient hover with scale animation
- Subtle border: `border-night-700/50`

---

### Verification Results (Right)

```
╔═══════════════════════════════════════════╗
║  Verification Analysis                    ║
║  Hallucination detection complete         ║
║                                           ║
║  ┌─────────────┐  ┌──────────────────┐   ║
║  │ Trust Score │  │    Decision      │   ║
║  │             │  │                  │   ║
║  │   95.25%    │  │  ✓  Accept      │   ║
║  │ [Animated]  │  │  [Glowing]      │   ║
║  │ ▓▓▓▓▓▓▓▓░░  │  │  High confidence │   ║
║  └─────────────┘  └──────────────────┘   ║
║                                           ║
║  Field Confidence Breakdown               ║
║  ┌─────────────────────────────────────┐ ║
║  │ Invoice Number          100%  High  │ ║
║  │ ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓               │ ║
║  └─────────────────────────────────────┘ ║
║  ┌─────────────────────────────────────┐ ║
║  │ Date                     96%  High  │ ║
║  │ ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓░                │ ║
║  └─────────────────────────────────────┘ ║
║  ┌─────────────────────────────────────┐ ║
║  │ Total Amount             98%  High  │ ║
║  │ ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓               │ ║
║  └─────────────────────────────────────┘ ║
╚═══════════════════════════════════════════╝
```

**Animations:**
- Score: Counts from 0 → 95.25% over 1 second
- Glow: Pulses with 3-second breathing cycle
- Cards: Stagger in with 100ms delays
- Bars: Fill with smooth ease curve

---

## 🎬 Animation Choreography

### Entrance Sequence (0-2 seconds)

```
0.0s: Header fades in (opacity 0 → 1, y: -20 → 0)
0.2s: Left panel slides in (x: -40 → 0)
0.3s: Right panel slides in (x: 40 → 0)
0.5s: Ambient orbs begin slow drift
1.0s: Footer fades in
2.0s: All elements settled, awaiting input
```

### Verification Flow (User clicks "Run Verification")

```
0.0s: Button shows spinner
      Right panel fades out slightly
0.8s: API call complete (deliberate delay for premium feel)
      Results panel fades in (opacity 0 → 1, y: 20 → 0)
1.0s: Trust score begins count-up animation
1.2s: Decision badge fades in with pulse
1.3s: First field card slides in
1.4s: Second field card slides in
1.5s: Third field card slides in
1.6s: Fourth field card slides in
2.0s: All bars fill simultaneously
2.5s: Glow effects stabilize to breathing cycle
```

### Ambient Motion (Continuous)

```
Gradient drift:   20-second infinite loop
Orb drift:        20-25 second irregular paths
Glow pulse:       3-second breathing cycle
Badge pulse:      2-second icon scale cycle
```

---

## 🖼️ Layout Grid

### Desktop (1920×1080)

```
┌──────────────────────────────────────────┐
│                 HEADER                   │
│              (16% height)                │
├────────────────┬─────────────────────────┤
│                │                         │
│   INSPECTION   │    RESULTS              │
│     PANEL      │     PANEL               │
│   (48% width)  │   (48% width)           │
│                │                         │
│   (70% height) │  (70% height)           │
│                │                         │
├────────────────┴─────────────────────────┤
│               FOOTER                     │
│              (14% height)                │
└──────────────────────────────────────────┘
```

**Spacing:**
- Container: `max-w-7xl mx-auto`
- Padding: `px-6 py-12`
- Gap: `gap-8` between panels

---

## 🎨 Typography Scale

### Headings
```
H1:  text-4xl  font-light  tracking-tight     (Sentinel IDP)
H2:  text-2xl  font-light                     (Panel headers)
H3:  text-lg   font-light                     (Section titles)
H4:  text-sm   font-medium tracking-wide      (Labels)
```

### Body Text
```
Large:   text-lg    font-light  tracking-wide
Normal:  text-base  font-light
Small:   text-sm    font-light
Tiny:    text-xs    font-light
```

### Monospace (Code/Data)
```
OCR/JSON:  font-mono text-sm leading-relaxed
```

**Font Families:**
- Sans: `Inter` (weights 300-500)
- Mono: `JetBrains Mono` (weight 400)

---

## 🌟 Special Effects

### Glass Morphism
```css
.glass-panel {
  background: rgba(8, 23, 42, 0.4);
  backdrop-filter: blur(48px);
  border: 1px solid rgba(10, 29, 51, 0.5);
  border-radius: 1rem;
}
```

### Glow Effects
```css
/* ACCEPT glow */
box-shadow: 
  0 0 20px rgba(52, 211, 153, 0.15),
  0 0 40px rgba(52, 211, 153, 0.05);

/* Breathing animation */
@keyframes glow-pulse {
  0%, 100% { opacity: 0.5; }
  50%      { opacity: 1.0; }
}
```

### Grain Texture
```css
/* Subtle noise for depth */
.grain-texture::before {
  content: '';
  background: SVG noise filter;
  opacity: 0.5;
  pointer-events: none;
}
```

---

## 🎯 Hover States

### Buttons
```
Default:  bg-gradient-to-r from-night-600 to-night-700
Hover:    scale(1.02) from-night-500 to-night-600
Active:   scale(0.98)
Disabled: bg-night-700 cursor-not-allowed
```

### Inputs
```
Default:  border-night-700/60
Focus:    border-night-500/80 ring-2 ring-night-500/20
```

### Cards
```
Default:  border-night-700/30
Hover:    border-night-600/50
```

---

## 📐 Spacing System

### Panel Padding
```
Outer: p-8   (32px all sides)
Inner: space-y-8  (32px vertical gaps)
```

### Component Gaps
```
Large:   gap-8   (32px)
Medium:  gap-6   (24px)
Small:   gap-4   (16px)
Tiny:    gap-3   (12px)
```

### Margins
```
Section: mb-16  (64px)
Header:  mb-4   (16px)
Label:   mb-3   (12px)
```

---

## 🎭 State Visualization

### Trust Score Colors

```
Score ≥ 85%:   #34d399  ████  ACCEPT (Soft Emerald)
60% ≤ Score < 85%:   #fbbf24  ████  REVIEW (Warm Amber)
Score < 60%:   #ef4444  ████  REJECT (Deep Crimson)
```

### Decision Badges

**ACCEPT**
```
┌─────────────────────┐
│  ○              │
│ ✓  Accept           │
│    High confidence  │
└─────────────────────┘
└─ Emerald glow, breathing pulse
```

**REVIEW**
```
┌─────────────────────┐
│  ○              │
│ ⚠  Review           │
│    Medium confidence│
└─────────────────────┘
└─ Amber glow, breathing pulse
```

**REJECT**
```
┌─────────────────────┐
│  ○              │
│ ✕  Reject           │
│    Low confidence   │
└─────────────────────┘
└─ Crimson glow, breathing pulse
```

---

## 🌊 Gradient Backgrounds

### Main Background
```css
background: linear-gradient(
  135deg,
  #050f1d 0%,   /* Deep Night 950 */
  #08172a 25%,  /* Deep Night 800 */
  #0a1d33 50%,  /* Deep Night 700 */
  #08172a 75%,  /* Deep Night 800 */
  #050f1d 100%  /* Deep Night 950 */
);
background-size: 400% 400%;
animation: gradient-drift 20s ease infinite;
```

### Button Gradients
```css
from-night-600 to-night-700  /* Default */
from-night-500 to-night-600  /* Hover */
```

---

## 🎬 Timing Functions

### Easing Curves
```
Ease-out cubic:  [0.16, 1, 0.3, 1]  (entrance)
Ease-in-out:     ease-in-out         (loops)
Linear:          linear               (spinners)
```

### Durations
```
Ultra-fast:  150ms   (ripples)
Fast:        300ms   (hover states)
Medium:      600ms   (panel reveals)
Slow:        1000ms  (score counting)
Very slow:   3000ms  (breathing)
Ambient:     20000ms (drift)
```

---

## 💡 Design Principles

### What We Did
✅ Soft darkness (#050f1d), not pure black
✅ Slow animations (3-20s), not fast (300ms)
✅ Breathing motion, not dancing
✅ Restrained glows, not harsh neon
✅ Editorial spacing, not cramped
✅ Glass panels, not solid cards
✅ Custom palette, not default Tailwind

### What We Avoided
❌ Pure black backgrounds (#000000)
❌ Fast flashy animations
❌ Harsh neon cyberpunk colors
❌ Default Material/Bootstrap components
❌ Generic AI dashboard layouts
❌ Solid opaque panels

---

## 🎯 Quality Checklist

- [x] Background drifts slowly (20s cycle)
- [x] Glows pulse like breathing (3s cycle)
- [x] Cards stagger in elegantly (100ms delays)
- [x] Score counts up smoothly (1s duration)
- [x] Fonts are premium (Inter + JetBrains)
- [x] Colors are muted (no harsh neon)
- [x] Spacing is editorial (generous gaps)
- [x] Borders are subtle (translucent)
- [x] Hover states are smooth (300ms)
- [x] Overall mood is calm, intelligent, confident

---

**Every pixel serves the philosophy:**

> "This is a precision forensic tool used by professionals,  
> not a web form filled out by casual users."

**Built with taste. 🎨**
