# Hub

`pixme hub` turns a rendered sprite into a static website: every animation on a moving wall and in a diary of
the days you made them, with a card per animation to preview it and take it as GIF, PNG, JPG, emoji, APNG,
sprite sheet or frames. GIFs are built in the browser at the size, background, speed and repeat you pick.

```sh
pixme hub [--dir D] [--out DIR] [--title TEXT] [--secret]
```

It writes `<dir>/hub/` (or `--out`). Run it again after `pixme render` to update it.

| Flag | What it does |
| --- | --- |
| `--title` | The name on the page and the home-screen icon. Default: the sprite folder's name. |
| `--secret` | Puts the files under `files/<random>/` instead of `files/`. The random part is kept on every rebuild, so links stay the same. There is no login: anyone with the page can still reach the files. |

What is in the folder: `index.html`, the wall's frame atlas and small GIFs (`export/`), the GIF encoder
(`vendor/`), icons made from `base.png` (`icons/`), and every file to download in `files/` with an
`index.json` and a `README.txt` for agents. `robots.txt` and `_headers` ask search engines not to index it.

A rebuild replaces only those parts; anything else you put in the folder stays.

**Dates.** The diary groups animations by the day they were made. The first build takes that day from the
newest modification time of the action's frame files; after that it is kept in `files/index.json`, so later
renders do not move it. To change a date, edit `made` there and rebuild.

## Open it

The page fetches its files, so serve it rather than opening the file:

```sh
cd hub && python -m http.server 8000      # then open http://localhost:8000
```

## Put it online

Any static host works. Two examples:

```sh
# Cloudflare Workers (static assets)
npx wrangler deploy --assets ./hub --name my-hub --compatibility-date 2026-12-15

# GitHub Pages: publish the folder to the gh-pages branch, then pick that branch in Settings > Pages
npx gh-pages -d hub --nojekyll
```
