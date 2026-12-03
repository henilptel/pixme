# Video fonts

The fonts the video draws with. `build.py` embeds them in `index.html` as data URIs, so the page needs no network
and every rebuild uses the same type. Only the weights the video uses are here.

| Font | Files | Used for | Source | Licence |
| --- | --- | --- | --- | --- |
| Jersey 10 | `jersey10/Jersey10-Regular.ttf` | the title, the speech bubbles, short labels | [google/fonts `ofl/jersey10`](https://github.com/google/fonts/tree/main/ofl/jersey10) (project: [googlefonts/soft-type-jersey](https://github.com/googlefonts/soft-type-jersey)) | SIL OFL 1.1, `jersey10/OFL.txt` |
| Sora | `sora/Sora-SemiBold.woff2`, `sora/Sora-Bold.woff2` | captions and other text | [sora-xor/sora-font `fonts/woff2`](https://github.com/sora-xor/sora-font/tree/master/fonts/woff2) | SIL OFL 1.1, `sora/OFL.txt` |
| JetBrains Mono | `jetbrainsmono/JetBrainsMono-Regular.woff2`, `jetbrainsmono/JetBrainsMono-SemiBold.woff2` | code, the prompt, commands | [JetBrains/JetBrainsMono `fonts/webfonts`](https://github.com/JetBrains/JetBrainsMono/tree/master/fonts/webfonts) | SIL OFL 1.1, `jetbrainsmono/OFL.txt` |

The files are unmodified copies. Each licence file comes from the same repository as its font.
