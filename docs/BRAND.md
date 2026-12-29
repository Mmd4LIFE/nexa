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

Wordmark: the word Nexa set in Newsreader Medium, color Ember 400 on dark surfaces, or Ink 950 on light surfaces.

Do not:

- Stretch, outline, or add a drop shadow to the wordmark
- Pair the wordmark with a generic heart, flame, or speech-bubble icon
- Place the wordmark on a busy photograph without a solid scrim

Clear space: at least the height of the capital N on every side.

---

## 3. Color

The palette is **Ink & Ember**. Dark surfaces keep the Mini App quiet. Ember is the only loud color, reserved for action and the wordmark.

### Core tokens

| Token | Hex | Role |
| --- | --- | --- |
| Ink 950 | `#07080C` | App background, Telegram chrome |
| Ink 900 | `#0E1016` | Cards, sheets |
| Ink 800 | `#161922` | Inputs, secondary surfaces |
| Ink 700 | `#222733` | Avatar fallback, hairlines on dark |
| Paper 50 | `#F4EFE8` | Primary text on dark |
| Paper 100 | `#E7E0D4` | Secondary text |
| Paper 200 | `#CFC4B2` | Tertiary text, dividers on light |
| Ember 400 | `#E8B07A` | Wordmark, links, focus |
| Ember 500 | `#D4925A` | Primary buttons, selected chips |
| Ember 600 | `#B5743F` | Pressed primary |
| Tide 400 | `#8FB5AB` | Positive / calm accent |
| Tide 500 | `#6F9A90` | Soft success surfaces |
| Danger | `#E7A0A0` on `#3A1C1C` | Destructive actions |

### Usage

- Background is always Ink 950. Do not introduce pure black `#000` except photo scrims.
- Primary buttons: Ember 500 fill, Ink 950 label.
- Secondary buttons: transparent or Ink 800, Paper 50 label, 10% white border.
- Body text: Paper 50 at 100% for titles, 65% for supporting copy, 40% for meta.
- Never use Ember for large background fields. It is a signal, not a theme wash.
- Tide is for privacy, safety, and quiet confirmation. It is not a second primary.

### Contrast

Paper 50 on Ink 950 and Ink 950 on Ember 500 both meet WCAG AA for UI text. Do not place Ember 400 text on Ember 500. Do not place Paper 50 at 40% opacity on photographs.

### Telegram chrome

Header and background: `#07080C`.

---

## 4. Typography

Two families only.

| Role | Family | Weights | Use |
| --- | --- | --- | --- |
| Display | **Newsreader** | 500, 600 | Wordmark, page titles, marketing headlines |
| UI | **Manrope** | 400, 500, 600, 700 | Body, buttons, forms, navigation |

Newsreader is editorial and adult. Manrope stays readable at 11–15px inside Telegram.

### Scale

| Style | Size / line | Family |
| --- | --- | --- |
| Display XL | 48–60 / 1.05 | Newsreader 500 |
| Display L | 32–36 / 1.15 | Newsreader 500 |
| Title | 22–24 / 1.2 | Newsreader 500 |
| Body | 15 / 1.5 | Manrope 400 |
| UI | 14 / 1.4 | Manrope 500 |
| Meta | 12 / 1.4 | Manrope 500 |
| Kicker | 11 / 1.2, tracking 0.18em, uppercase | Manrope 600 |

Do not use Inter, Roboto, or system UI as the brand face. Do not set body copy in Newsreader. Do not use more than two weights of Newsreader on one screen.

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

- Keep surfaces dark, type warm, actions ember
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
