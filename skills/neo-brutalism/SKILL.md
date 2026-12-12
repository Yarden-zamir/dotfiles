---
name: neo-brutalism
description: Apply neo-brutalism to apps, pages, mockups and dashboards. Use it by default for Kitshn and projects without a design system. Keep an established design system unless the user requests a restyle.
license: MIT
---

# Neo-brutalism

Use [neo.css](assets/neo.css) for the palette, typography and component styles.
Copy the relevant rules into the project. Reuse its shared components.
For native apps, map the same tokens to the platform controls.

## Layout and type

- Put flat cards on a lilac canvas with dots every 16px. Switch tokens with the system appearance.
- Give surfaces, controls and cells a solid 2px ink border and a 0.25rem radius.
- Offset hard shadows down and right by 4px on cards, 3px on controls and 2px on stickers. Only the innermost surface casts a shadow.
- Use Bricolage Grotesque at 18px. Use weight 800 for headings and labels, 700 for buttons. Set section labels in uppercase at 0.7rem with 0.06em spacing.
- Use JetBrains Mono for code and IDs. Highlight inline code with a selection band. Bundle fonts for private or offline apps.
- Use flat fills. Reserve gradients for hard patterns or the main action.

## Color and state

- Use purple for the primary action. Use the focus token for keyboard focus.
- Use yellow for selection in light mode and purple in dark mode. Pair each fill with its foreground token.
- Give selected rows an 8px left edge and no shadow. Mark selected segments with `aria-pressed` or `aria-selected`.
- Tilt status stickers up to 4° in either direction. Use black text on green for success, yellow for pending and pink for other states. Vary adjacent angles.
- Mark completed items with a tilted, outlined check in the stamp color. Show progress with text or a sticker.

## Interaction

- Keep semantic controls and keyboard behavior. Replace native visuals with the classes in the stylesheet.
- Wrap each checkbox, radio or switch in a label with a hit area of at least 1.75rem. Use lavender for on states. Only radios are round.
- Lift buttons 1px on hover. Press them 3px into the shadow on click. Stretch the switch knob on press.
- On a user action that turns a control on, animate its scale from 0.88 to 1 over 300ms. Skip animation on render and for reduced motion.
- Give each control, option, sticker and short label a one-sentence hint. Show it after 300ms on hover and immediately on keyboard focus. Hide it on exit, blur or Escape.
- Use a portal and `aria-describedby` for app tooltips. For static pages, use `data-tip`. Remove native `title` hints. Keep essential instructions visible on touch screens.
- Use segments for short lists and menus for longer ones. Offer presets for dates and colors. Keep context actions available from the keyboard.
- Use cards for menus, dialogs and panels. Dim dialogs with a flat scrim. Give panels a header, expand action and close button.

## Verify

Inspect both modes at desktop and narrow widths. Check keyboard order, focus, touch targets and tooltip placement.
Calculate text contrast against each actual fill. Require at least 4.5:1 for normal text.
