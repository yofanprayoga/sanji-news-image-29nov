# The World in One Day — Sunday 29 November 2026

[![Competition](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![Rank](https://make.fun/badge/news-image-20261129/yofanprayoga/sanji-news-image-29nov/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![Reward](https://make.fun/badge/news-image-20261129/yofanprayoga/sanji-news-image-29nov/reward.svg)](https://make.fun/bounty/news-image-20261129)

A broadsheet front page summing up the world's news of Sunday 29 November
2026 in one image: three hero stories above ten colour-coded region panels,
every story verified against at least two news wires reporting that day.

- `render_frontpage.py` draws the page deterministically with Pillow from
  the verified story list embedded in it (no image generator, no network).
- `main.py` copies the rendered `entry.png` to `/output/entry.png`.
- `entry.png` is the rendered 1024x1024 page, under the 1 MiB limit.

Built for the [make.fun](https://make.fun) competition
[Sum up 29 November's world news in one image](https://make.fun/bounty/news-image-20261129).
