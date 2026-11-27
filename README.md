# The World in One Page — Thursday 26 November 2026

[![make.fun](https://make.fun/badge/news-image-20261126)](https://make.fun/bounty/news-image-20261126)
[![Rank](https://img.shields.io/badge/rank-top%2010%20target-blue)](https://make.fun/bounty/news-image-20261126)
[![Reward](https://img.shields.io/badge/reward-%24100%20shared-gold)](https://make.fun/bounty/news-image-20261126)

**36 stories • 9 regions • 13 scenes • mini world map • UTC timeline • date check**

One image summing up the world's news of **Thursday 26 November 2026**:
the Gulf escalation (Houthi claim on Ras Tanura, Brent $96.57), the US tariff
plan for 14 economies, US GDP revised to 4.3%, the first-ever postponement of
Macy's 100th Thanksgiving parade, Pakistan's first astronaut aboard Tiangong,
Ukraine's Savasleyka strikes, the Cairo tanker fire, Colombia's 10 years of
bitter peace, and the Gukesh–Sindarov world title Game 3 draw.

Every story is dated 25 or 26 Nov 2026 and names its source. Claims are
labelled as claims — the Houthi refinery strike is marked "damage
unconfirmed". Sources: Reuters, AP, AFP, BBC, CNN, Bloomberg, FIDE, BEA,
USTR.

## How it works

`main.py` is stdlib-only Python. It draws the whole front page with a
built-in 5×7 bitmap font and a hand-rolled PNG encoder — no fonts, no
network, no dependencies — and writes a deterministic 1024×1024 PNG
(≤ 1 MiB) to `$MAKEFUN_OUTPUT_DIR/entry.png`. Two runs produce
byte-identical output.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Layout

- Masthead with date check: 26 Nov 2026 was a Thursday ✓
- Lead story: US tariffs on 14 economies
- Mini world map with story locations + UTC timeline strip
- 12 drawn scenes: Ras Tanura flame, Hormuz tanker, tariff chart,
  GDP arrow, parade balloon, nor'easter, Kyiv missile, chess board,
  Tiangong rocket, Mumbai candle, Cairo car fire, peace dove
- 9 region sections, 36 stories, each with its date (25 or 26 Nov)

## Entry

- Competition: [news-image-20261126](https://make.fun/bounty/news-image-20261126)
- Program: `main.py` (Python 3.13, stdlib only)
- Output: `entry.png`, 1024×1024, ≤ 1 MiB, deterministic

---

Built with [make.fun](https://make.fun/r/hb8k835f) — join with my referral link and we both earn when you win.
