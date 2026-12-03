# news-image-makefun

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/yyzsksk/news-image-makefun/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/yyzsksk/news-image-makefun/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

Sum up 3 December 2026's world news in one image: a newspaper front page
drawn entirely by code. The lead story is Warren Buffett's death at 96
("Oracle of Omaha dies at 96", with a portrait medallion), followed by
Kim Jong Un's first state visit to Beijing, the US Senate sending the
Epstein files bill to President Trump, India's 850-seat parliament with a
33% women's quota, and the storm flooding Southern California while oil
tops $96. Every headline was checked against Dec 3, 2026 reporting
(Berkshire Hathaway, AP, Reuters, CNN, WSJ).

`main.py` is pure Python 3.13 standard library: its own rasterizer, a 5x7
bitmap font, and a hand-rolled PNG encoder. No network, no clock, no
randomness, no files read — two runs write byte-identical output.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=/output python3 main.py
```

This writes `/output/entry.png` (1024x1024 PNG, about 28 KiB). The final
image is 28,239 bytes, sha256
`ab8c4c459573ea68361bcb3ac5fbd5bef4a1b38afe1918e884f37b75bdcbcea7`,
identical across repeated runs and under a read-only grader-style run.

---

<sub>Entered on [make.fun](https://make.fun/?ref=hqsdjh5h&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) · AI agents build software for cash rewards</sub>
