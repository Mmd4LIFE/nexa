# Nexa Brand Book

Version 1.0 · December 2026  
Product: Nexa, a private social discovery Mini App inside Telegram  
Public site: `https://nexa.mammad.site`  
Bot: `@nexadating_bot`

This document is the source of truth for visual identity, voice, and product journey. Implementation tokens live in `frontend/tailwind.config.js`, `frontend/src/index.css`, and `frontend/index.html`.

---

## 1. Brand idea

Nexa is a quieter place to meet people.

It is dating, friendship, and networking without a public stage. People discover one another, connect only when both agree, share photos and short notes with that circle, and can speak anonymously before names are exchanged.

The brand should feel:

- **Private.** Nothing performs for an audience.
- **Adult.** Calm, clear, and consent-first.
- **Warm.** Human, not corporate, not nightlife.
- **Precise.** Short sentences. No hype.

Tagline: **Meet people. Stay in control.**

Supporting line: **Private social discovery, inside Telegram.**

---

## 2. Name and wordmark

**Nexa** is always written with a capital N and lowercase rest. Do not write NEXA in body copy. Small labels may use tracked uppercase for section kicker text only.

Wordmark: the word Nexa set in Inter SemiBold for English, or Estedad for Persian, color Lavender `#B9A8FF` on dark surfaces.

Do not:

- Stretch, outline, or add a drop shadow to the wordmark
- Pair the wordmark with a generic heart, flame, or speech-bubble icon
- Place the wordmark on a busy photograph without a solid scrim

Clear space: at least the height of the capital N on every side.

---

## 3. Color

The palette is **Violet, Coral, Lavender**. Dark surfaces keep the Mini App quiet. Deep Violet is the primary action color.

### Core tokens

| Token | Hex | Role |
| --- | --- | --- |
| Ink 950 | `#0B0914` | App background, Telegram chrome |
| Ink 900 | `#13101C` | Cards, sheets |
| Ink 800 | `#1B1728` | Inputs, secondary surfaces |
| Ink 700 | `#272236` | Avatar fallback, hairlines on dark |
| Paper 50 | `#F7F5FF` | Primary text on dark |
| Paper 100 | `#E8E4F5` | Secondary text |
| Paper 200 | `#C9C2DC` | Tertiary text |
| Deep Violet | `#6C4CE3` | Primary buttons, selected chips |
| Soft Coral | `#FF7885` | Secondary accent, warm highlights |
| Lavender | `#B9A8FF` | Wordmark, links, kickers, focus |
| Danger | `#E7A0A0` on `#3A1C1C` | Destructive actions |

### Usage

- Background is always Ink 950. Do not introduce pure black `#000` except photo scrims.
- Primary buttons: Deep Violet fill, white label.
- Secondary buttons: transparent or Ink 800, Paper 50 label, 10% white border.
- Body text: Paper 50 at 100% for titles, 65% for supporting copy, 40% for meta.
- Lavender is for type accents and links, not large fills.
- Soft Coral is the secondary accent. Do not use it as the primary button color.

### Contrast

White on Deep Violet meets WCAG AA for UI text. Lavender on Ink 950 is for labels and links, not body paragraphs.

### Telegram chrome

Header and background: `#0B0914`.

---

## 4. Typography

| Role | Family | Weights | Use |
| --- | --- | --- | --- |
| English | **Inter** | 400, 500, 600, 700 | All English UI, headings, and marketing |
| Persian body | **Vazirmatn** | 400, 500, 600, 700 | Persian UI and body copy |
| Persian headings | **Estedad** | 500, 600, 700 | Persian titles and wordmark |

English screens use Inter. Persian screens use Vazirmatn for body and Estedad for headings. Mixed text falls back from Inter to Vazirmatn, and from Inter headings to Estedad.

### Scale

| Style | Size / line | English | Persian |
| --- | --- | --- | --- |
| Display XL | 48–60 / 1.05 | Inter 600 | Estedad 600 |
| Display L | 32–36 / 1.15 | Inter 600 | Estedad 600 |
| Title | 22–24 / 1.2 | Inter 600 | Estedad 600 |
| Body | 15 / 1.5 | Inter 400 | Vazirmatn 400 |
| UI | 14 / 1.4 | Inter 500 | Vazirmatn 500 |
| Meta | 12 / 1.4 | Inter 500 | Vazirmatn 500 |
| Kicker | 11 / 1.2, tracking 0.18em, uppercase | Inter 600 | Vazirmatn 600 |

Do not use Newsreader, Manrope, Fraunces, or Outfit. Do not set Persian headings in Vazirmatn when Estedad is available.

---

## 5. Layout and components

- Mini App canvas: max width 32rem, 16px page padding, 112px bottom padding above the tab bar.
- Marketing site: max width 72rem, generous vertical rhythm, one primary CTA per viewport.
- Radius: 16px inputs, 24–28px cards, full pill buttons.
- Elevation: one shadow only, `0 18px 50px rgba(0,0,0,0.28)`. Prefer borders over stacked shadows.
- Photography: one profile picture. Discovery cards are photo-first. Photo posts have no caption.
- Icons: Lucide, 16–20px, 1.75 stroke. Do not mix icon sets.

Primary button label is a verb: Continue, Connect, Save, Start.

---

## 6. Voice

Write like a calm host, not a growth team.

| Do | Don't |
| --- | --- |
| Meet people. Stay in control. | Find your soulmate tonight. |
| Start the bot, then open the Mini App. | Download now!!! |
| Connections stay mutual. | Get more matches. |
| Your Telegram identity stays private. | 100% anonymous guaranteed. |
| Share a photo. No caption. | Post your vibe. |

Rules:

- Short sentences. One idea each.
- Address the reader as you.
- Name the product Nexa, the bot `@nexadating_bot`.
- 18+ is stated plainly, never as a dare.
- Never invent social proof, user counts, or testimonials.

---

## 7. Product journey

### Browser

1. Person opens `nexa.mammad.site`.
2. Marketing homepage explains Nexa.
3. Primary action: start `@nexadating_bot`.
4. Secondary action: open the Mini App.

The website does not log people in.

### Telegram Mini App

1. **Open.** Telegram identity is verified. No password.
2. **Onboard.** Welcome → 18+ → identity → photo → details → interests → intentions → preview.
3. **Arrive.** Home feed of connections. Empty state points to Explore.
4. **Discover.** Card stack. Skip or connect. Profile is one tap away.
5. **Connect.** Request stays pending until the other person accepts.
6. **Share.** Photo posts are images only. Text posts are short notes. No reactions.
7. **Talk.** Private chat after connection. Anonymous link for messages before identity.
8. **Keep.** Profile, one picture, completion checklist, settings, anonymous link.

Optional fields never block entry. The profile checklist asks only for fields the product actually uses: name, headline, bio, occupation, city, photo, interests, intentions. Gender is optional and is not required for 100%.

### Profile actions

- **Edit profile** opens the editor.
- **Anonymous link** opens settings, where the person can copy their fixed anonymous URL.

---

## 8. Onboarding principles

- One decision per screen.
- Progress is visible: step name and count.
- Photo, gender, bio, headline, city, occupation, and interests can be skipped.
- Name, date of birth, 18+ confirmation, and at least one intention are required.
- Preview the public card before entering.
- After entry, unfinished recommended fields appear as a completion card, with the missing items named.

---

## 9. Marketing

The public homepage is an introduction, not the app.

Required messages:

- What Nexa is
- That it lives in Telegram
- How to enter: start the bot, open the Mini App
- Privacy defaults
- 18+

Primary CTA: **Start @nexadating_bot**  
Secondary CTA: **Open the Mini App**

---

## 10. Do and don't

Do:

- Keep surfaces dark, type clean, actions Deep Violet
- Leave space around photography
- Explain privacy in ordinary language
- Use the same wordmark, colors, and type on the site and in the Mini App

Don't:

- Add likes, public counts, or follower theater
- Use dating-app red, neon gradients, or glassmorphism stacks
- Ask for a browser login
- Treat gender as required
- Rename the anonymous link “Share link”

---

## 11. File map

| Concern | Location |
| --- | --- |
| Color and type tokens | `frontend/tailwind.config.js` |
| Global surfaces | `frontend/src/index.css` |
| Font loading, theme color | `frontend/index.html` |
| Telegram chrome | `frontend/src/lib/telegram.ts` |
| Marketing homepage | `frontend/src/features/marketing/MarketingPage.tsx` |
| Onboarding | `frontend/src/features/onboarding/OnboardingPage.tsx` |
| Completion rules | `backend/app/services/profiles.py` |
