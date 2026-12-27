# GitHub profile page and Homebrew tap site

- The **profile page** at [github.com/Yarden-zamir](https://github.com/Yarden-zamir) shows the checkout, the receipt, a ticket for each live site and the ON TAP card.
- The **tap site** at [brew.yarden-zamir.com](https://brew.yarden-zamir.com) lists the tools in [Yarden-zamir/homebrew-tap](https://github.com/Yarden-zamir/homebrew-tap).

## Profile page

A GitHub Actions job draws the page and commits it. No server answers, and no secret is stored in the repository.
All code is in [Yarden-zamir/Yarden-zamir](https://github.com/Yarden-zamir/Yarden-zamir).

```
Qlik PCM vps, cron 03:47 and 15:47 (its local time)
   └─ send-account.sh: totals that only Yarden's login sees ──► repository variable ACCOUNT_NUMBERS
        └─ starts profile.yml (the schedule of GitHub is a backup, often hours late)
             ├─ collect.py ◄── GitHub, Modrinth, CurseForge, the tap, kitshn, certificate log, each site
             ├─ render.py  ──► README.md and profile/img/
             └─ commit to main, and an issue if a source is old
```

| File | Job |
|---|---|
| `profile/collect.py` | The only part that reads the internet. It writes `profile/data.json`. |
| `profile/render.py`, `shop.py`, `draw.py` | Draw from `data.json` only |
| `profile/intro.md` | The only text written by hand |
| `profile/send-account.sh` | Runs on the VPS as `~/.local/bin/send-github-profile-account`. After a change, copy it there again. |

### Access

- GitHub makes a token for each run. It cannot read private repositories.
- kitshn recognises the run by its OIDC token and shows it public cards only.
- `send-account.sh` uses the `gh` login of the VPS. It sends numbers and dates and never a name.

### Which sites get a ticket

- Every site that a stranger can open, from kitshn, the certificate log and the repositories. The newest commit comes first.
- The kitshn map is the switch. A site in the Room Archive, Private, Shared files or Family and friends (public) stays off the page. `SHOWN` in `collect.py` holds the exceptions.
- `HIDDEN` in `collect.py` hides a host for good.
- A site that is down keeps a ticket that says "back soon" for 3 days.

### When something breaks

- Each source keeps its last good answer. After 3 days the receipt says "old numbers", and an issue opens for Yarden. It closes itself after the next good run.
- Old account numbers mean that the VPS does not send. Read `~/.local/state/send-github-profile-account.log` there, and check `gh auth status`.
- GitHub keeps a picture for about 5 minutes, so a change shows with a delay.

## Tap site

- Host: kitshn serves it as a static site (recipe `kitshn.recipe.ts`). Never run `wrangler deploy` for it.
- Source: `site/build.mjs` and `site/page.html` in [Yarden-zamir/homebrew-tap](https://github.com/Yarden-zamir/homebrew-tap).
- Deploy: the `site.yml` workflow. It runs on each push to `main` that changes `Formula/**`, `Casks/**`, `site/**` or the recipe. You can also start it by hand. A pull request gets a preview.

```
project release ──► formula sync pull request ──► automerge (merges with TOKEN) ──► push to main
                                                                                    └─► site.yml: node site/build.mjs ──► kitshn deploy
```

`build.mjs` reads three sources:

- `Formula/*.rb` and `Casks/*.rb` for name, description, version, license, dependencies, caveats and what a Mac needs.
- git history for the date of the last formula change.
- The GitHub release feed of each project for the release date and name.

It writes `site/dist/index.html` and `site/dist/formulae.json`, and copies the fonts and the icon.

Homebrew refuses a tool from a tap that is not trusted. Thus each install line on the page runs `brew trust` first, and each Brewfile entry says `trusted: true`.

### Secrets and variables

| Name | Kind | Use |
|---|---|---|
| `TOKEN` | Secret | automerge. A push with `GITHUB_TOKEN` does not start other workflows, so `site.yml` would not run. |

## Troubleshooting

- The Mac keeps old DNS answers after DNS changes. Test a host with `curl --resolve <host>:443:<ip>` and an IP from `dig @1.1.1.1 <host>`.
