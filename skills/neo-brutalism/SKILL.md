---
name: neo-brutalism
description: Apply neo-brutalism to apps, pages, mockups and dashboards. Follow Kitshn’s local UI guidance. Default to this style for projects without a design system. Preserve an established design system unless the user requests a restyle.
license: MIT
---

# Neo-brutalism

Start with the nearest screen and its shared components. Follow the project's UI guidance. For a scoped change, keep the surrounding theme intact.

Use [neo.css](assets/neo.css) as the source for tokens and component styles. Copy only the relevant rules into the project's existing styles. Its root, body and universal selectors affect the entire app. For native UI, map the tokens to platform controls.

## Give the page depth

- Set flat cards on a lilac canvas with a 16px dot grid. Follow the system appearance for dark tokens. Reserve gradients for hard patterns or the main action.
- Give surfaces, controls and cells a 2px solid ink border and a 0.25rem radius. Only the innermost surface casts a hard shadow. Offset it down and right by 4px for cards, 3px for controls and 2px for stickers.
- Set Bricolage Grotesque at 18px. Use weight 800 for headings and labels, 700 for buttons. Set section labels in uppercase at 0.7rem with 0.06em letter spacing.
- Use JetBrains Mono for code and IDs. Put a selection band behind inline code. Bundle the fonts for private or offline apps.

## Show what changed

- Use purple for the primary action and `--focus` for keyboard focus. Pair each fill with its foreground token.
- Select in yellow in light mode and purple in dark mode. Give selected rows an 8px left edge and remove their shadow.
- Give status stickers black type on green for success, yellow for pending and pink for other states. Vary adjacent tilts within ±4°. Show progress in text or a sticker. Stamp completed items with a tilted, outlined check in `--stamp`.
- Use segments for short lists and menus for longer ones. Never ship a native `<select>`: build the picker from `.menu`, with keyboard support, and with search for a long list. Match the semantics to the interaction. Use `aria-pressed` for toggle buttons and `aria-selected` for roles that support selection. Offer presets for dates and colors.
- Use cards for menus, dialogs and panels. Dim the background of a dialog with a flat scrim. Give panels a header, expand action and close button.

## Wire the controls

Keep semantic controls, keyboard behavior and keyboard access to context actions. Reuse the app's interaction code. The stylesheet supplies only part of the behavior.

- Wrap each checkbox, radio and switch in a label with a hit area of at least 1.75rem. Use lavender for on states. Only radios are round.
- Lift buttons 1px on hover. Press them 3px into the shadow on click. Stretch the switch knob on press.
- Animate scale from 0.88 to 1 over 300ms only when a user action turns a control on. Skip the animation on render and for reduced motion.
- Give each control, option, sticker and short label a one-sentence hint. Show it after 300ms on hover and immediately on keyboard focus. Hide it on exit, blur or Escape. Remove native `title` hints. Keep essential instructions visible on touch screens.
- In apps, use a portal and `aria-describedby`. On static pages, use `data-tip`. Its CSS handles hover and focus only. Add Escape dismissal that keeps the hint hidden until the next hover or focus, without moving focus.

## Verify

Inspect changed states beside peer components at desktop and narrow widths in both modes. Check keyboard order, visible focus, touch targets and tooltip clipping. Press Escape while the trigger still has focus. Test initial, user-activated and reduced-motion states. Calculate contrast against each actual fill, including selected states. Require at least 4.5:1 for normal text.
