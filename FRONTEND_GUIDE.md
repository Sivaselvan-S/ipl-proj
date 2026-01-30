# Sentinel IDP Frontend - Design Documentation

## 🎨 Design Philosophy

This frontend is **intentionally not generic**. Every design decision prioritizes **human craft over AI templates**.

### Core Design Principles

1. **Soft Night Darkness** - Not pure black (#000000), but deep navy/charcoal gradients
2. **Breathing Motion** - Animations feel like respiration, not dancing
3. **Editorial Typography** - Inter & JetBrains Mono for product-grade feel
4. **Forensic Aesthetic** - Inspecting intelligence, not filling forms
5. **Restrained Glow** - Subtle luminescence, never harsh neon

---

## 🎭 Visual Language

### Color System

```
Background Layers:
  - Base: #050f1d (Deep Night 950)
  - Mid: #08172a (Deep Night 800)
  - Light: #0a1d33 (Deep Night 700)

Decision Colors (Muted & Sophisticated):
  - ACCEPT: #34d399 (Soft Emerald)
  - REVIEW: #fbbf24 (Warm Amber)
  - REJECT: #ef4444 (Deep Crimson)

Accent Grays:
  - Text Primary: #e8edf5
  - Text Secondary: #7593bd
  - Text Dim: #476fa7
```

### Typography Hierarchy

```
Headers: Inter (light weight, generous spacing)
Code/Data: JetBrains Mono (monospace for OCR/JSON)
Body: Inter (light to medium weights only)
```

### Animation Timing

```
Fast: 300ms - Hover states
Medium: 600-800ms - Panel reveals
Slow: 3-20s - Ambient breathing effects
```

---

## 🏗️ Architecture

### Component Structure

```
app/
├── layout.tsx          # Root layout with fonts
├── page.tsx            # Main orchestration
└── globals.css         # Custom styles

components/
├── InspectionPanel.tsx      # Left: OCR + Fields input
├── VerificationResults.tsx  # Right: Results container
├── TrustScoreGauge.tsx      # Animated score display
├── DecisionBadge.tsx        # ACCEPT/REVIEW/REJECT badge
└── FieldScoreCard.tsx       # Individual field breakdown

types/
└── index.ts            # TypeScript interfaces
```

### State Flow

```
User Input (InspectionPanel)
    ↓
POST /verify (FastAPI backend)
    ↓
HallucinationJudge.verify_extraction()
    ↓
JSON Response
    ↓
VerificationResults (Animated reveal)
```

---

## 🎬 Animation Design

### Entrance Animations (Framer Motion)

**Panels**: Slide in from sides with ease curve `[0.16, 1, 0.3, 1]`
```tsx
initial={{ opacity: 0, x: -40 }}
animate={{ opacity: 1, x: 0 }}
transition={{ duration: 0.8, ease: [0.16, 1, 0.3, 1] }}
```

**Results**: Fade + slight lift
```tsx
initial={{ opacity: 0, y: 20 }}
animate={{ opacity: 1, y: 0 }}
```

**Field Cards**: Stagger by 100ms each
```tsx
delay: 0.1 + index * 0.1
```

### Ambient Effects

**Gradient Drift**: 20-second infinite loop
```css
animation: gradient-drift 20s ease infinite;
```

**Glow Pulse**: 3-second breathing cycle
```tsx
animate={{ opacity: [0.3, 0.6, 0.3] }}
transition={{ duration: 3, repeat: Infinity }}
```

---

## 🔧 Technical Setup

### Installation

```bash
cd frontend
npm install
```

### Development

```bash
# Terminal 1: Start backend API
cd ..
python backend_api.py

# Terminal 2: Start frontend
cd frontend
npm run dev
```

Open [http://localhost:3000](http://localhost:3000)

### Production Build

```bash
npm run build
npm start
```

---

## 🎨 Design Choices Explained

### Why Not Pure Black?
Pure black (#000000) creates harsh contrast and feels "digital void". Deep navy (#050f1d) maintains darkness while adding warmth and depth.

### Why Slow Animations?
Fast motion feels nervous. 3-6 second cycles mimic human breathing - calm, measured, professional.

### Why Glass Morphism?
`backdrop-blur-xl` creates layered depth without heavy borders. Feels modern and premium.

### Why Inter + JetBrains Mono?
- **Inter**: Product-grade sans-serif, excellent at small sizes
- **JetBrains Mono**: Designed for code, perfect for OCR/JSON display

### Why Gradient Backgrounds?
Static colors feel flat. Slow-moving gradients add dimension and life without distraction.

---

## 🚫 What This Frontend Does NOT Do

- ❌ No authentication/login
- ❌ No database storage
- ❌ No file uploads
- ❌ No real-time collaboration
- ❌ No Phase 2 features (semantic similarity, etc.)

**This is Phase 1 only**: Visualize `verify_extraction()` results beautifully.

---

## 🎯 Design Quality Checklist

- ✅ Custom color palette (not default Tailwind)
- ✅ Premium typography (Google Fonts loaded)
- ✅ Slow, breathing animations (3-20s cycles)
- ✅ Soft darkness (not pure black)
- ✅ Glass morphism panels
- ✅ Staggered entrance animations
- ✅ Ambient background motion
- ✅ Restrained glow effects
- ✅ Editorial spacing & hierarchy
- ✅ Feels like inspecting intelligence, not filling forms

---

## 🎨 Customization Guide

### Changing Decision Colors

Edit `tailwind.config.js`:
```js
colors: {
  'accept': {
    glow: '#34d399',  // Highlight color
    base: '#10b981',  // Primary color
    dim: '#065f46',   // Background tint
  },
}
```

### Adjusting Animation Speed

Edit component files:
```tsx
// Faster breathing (2s instead of 3s)
transition={{ duration: 2, repeat: Infinity }}

// Slower gradient (30s instead of 20s)
animation: gradient-drift 30s ease infinite;
```

### Changing Typography

Replace fonts in `app/layout.tsx`:
```tsx
import { Manrope, Fira_Code } from 'next/font/google'
```

---

## 📦 Dependencies

### Core
- **Next.js 14** - React framework
- **React 18** - UI library
- **TypeScript** - Type safety

### Animation
- **Framer Motion 11** - Smooth, production-grade animations

### Styling
- **Tailwind CSS 3** - Utility-first CSS (heavily customized)
- **PostCSS** - CSS processing

### Backend Communication
- **Axios** - HTTP client (alternative to fetch)

---

## 🎭 Design Inspiration

This frontend takes cues from:
- **Linear** (product-grade polish)
- **Raycast** (calm, confident UI)
- **Vercel** (editorial spacing)
- **Stripe** (restrained elegance)

**NOT inspired by:**
- Generic AI dashboards
- Material UI defaults
- Bootstrap templates
- Chakra UI examples

---

## 🚀 Future Enhancements (Phase 2+)

When Phase 2 adds semantic similarity:
- Add semantic score gauge next to fuzzy score
- Visualize agreement/disagreement between algorithms
- Show why semantic caught what fuzzy missed

These would maintain the same design language:
- Soft colors
- Slow animations
- Editorial hierarchy
- Forensic feel

---

## 💡 Philosophy Summary

> "This UI should feel like a professional using a precision tool,  
> not a user filling out a web form."

Every pixel, every animation, every color choice reinforces this.

**The frontend is not just functional - it's intentionally beautiful.**

---

## 📝 Notes for Developers

- Glass panels: `glass-panel` class (reusable)
- Premium inputs: `premium-input` class
- Decision glows: `glow-accept`, `glow-review`, `glow-reject`
- Grain texture: `grain-texture` class (adds subtle depth)
- Animated gradient: `animated-gradient` class

All custom styles in `globals.css`.

---

**Built with taste, not templates.** 🎨
