# Dr. Byte – weekly 10-minute videos (every Saturday, public at 19:00 Europe/Zurich)

Read by the Saturday scheduled task: it makes the episode listed for that Saturday.
Series: **The Dr. Byte Files** (long). Format 16:9 1920x1080, 9-12 min, plus 3-5 Shorts cut from it.

## What the big channels prove (research 15.12.2026, yt-dlp listings, views vs each channel's own median)
| Channel (millions of subs) | Top outliers | Pattern we borrow (never the titles or footage) |
|---|---|---|
| Coffeezilla | "Youtuber Accidentally Exposes the Scam He's Promoting" 12M · "Exposing the Gambling Epidemic" 10M | **Investigation of a scam system**: outrage + "here's how they get you" + protection. Long (14-50 min) still wins. |
| MagnatesMedia | "The Secret Chinese Company That Owns Everything" 12M (12x median) · "Ponzi: The Financial Idiot Who Scammed the World" 4.6M · "The Homeless Teen Who Created Louis Vuitton" 5.3M | **Historical figure + extreme contrast in the title** (idiot/scammed the world, homeless/created). Public-domain history = free archive pictures. |
| Barely Sociable | "The Dark Side Of The Silk Road" 13M (5.8x) | **"The dark side of…"** + hidden internet world, slow reveal. |
| Wendover Productions | "How the Trucking Industry Got So Terrible" 3.9M · "How American Cars Got So Bad" 3.3M | **"How X got so bad"**: an everyday frustration everybody has, explained as a system. |

Dr. Byte's twist on all four: every episode is a **case file with a diagnosis** – the story, the trick behind it,
how it reaches the viewer today, and a real prescription (how to protect yourself). That is the problem-solving
hook Maria asked for, and it keeps the channel in the finance / security lane advertisers pay for.

Rules: facts checked with sources in `videos/<slug>/plan.md`; living people and companies only with documented,
sourced facts (court rulings, regulator reports), never accusations; no real private people; jokes clearly jokes.

## The 10 episodes
| Saturday | Title (≤60) | Pattern | Story → diagnosis → prescription | Shorts from it | Sponsor fit |
|---|---|---|---|---|---|
| 19.12.2026 | The 1920 Scam That Still Steals Your Money Today | Historical figure + "still today" | Ponzi's postal-coupon scheme, its collapse, the same structure in modern pyramid and crypto "guaranteed returns" → 4 signs of a Ponzi | "50% in 45 days", "the 4 signs" | finance / investing |
| 26.12.2026 | How Subscriptions Learned to Trap You | How X got so bad | From 1920s book clubs' "negative option" to gym contracts and free trials; dark patterns; what consumer rules say → the 10-minute subscription audit | "the free-trial trick", "cancel in 3 clicks" | budgeting app / bank |
| 02.01.2027 | The Man Who Sold the Eiffel Tower… Twice | Historical figure, extreme contrast | Victor Lustig, his "rules" for con men, the Eiffel sale and the counterfeit box → the same psychology in today's DMs | "his 10 rules", "the money box" | security |
| 09.01.2027 | Why Every Price Ends in .99 (It's Not an Accident) | Everyday mystery explained | Left-digit effect, price anchoring, decoy pricing, "was/now" → how to shop without being steered | ".99 trick", "decoy menu" | budgeting app |
| 16.01.2027 | The Dark Side of "Buy Now, Pay Later" | "The dark side of…" | How BNPL makes money, late fees, stacking, what regulators changed → rules to use it safely | "Christmas, paid in February", "stacking" | neobank / budgeting |
| 23.01.2027 | Inside the Scam Factories Texting Your Phone | Investigation of a system | "Hi Mum" / wrong-number / "pig-butchering" scams and the industrial compounds behind them (UN and press reports) → the 30-second test for any stranger text | "wrong number?", "Hi Mum" | security / password manager |
| 30.01.2027 | Why Flight Prices Change Every Time You Look | How X got so bad | Dynamic pricing, fare classes, the cookies myth vs what is proven → how to actually book cheaper | "the cookie myth", "fare buckets" | travel eSIM / VPN |
| 06.02.2027 | Tulip Mania: The First Bubble (and Why We Keep Falling) | Historical + "still today" | Amsterdam 1637, what historians now dispute, every bubble since → the 3 questions before buying a hype | "a house for a tulip?", "FOMO" | finance |
| 13.02.2027 | The Most Expensive Valentine's Day: Romance Scams | Investigation (seasonal) | How romance scams are scripted, step by step (regulator reports) → red flags and how to help a parent | "never met, wants money", "the script" | security |
| 20.02.2027 | Is Your Phone Slowing Down on Purpose? | Everyday mystery + history | The 1920s light-bulb cartel, battery-throttling cases and settlements, what is myth → how to make a phone last 5 years | "the 1924 light bulb", "battery myth" | security / phone insurance |

## Production rules for every episode (the Saturday task follows these)
- 9-12 min, 16:9. Cold open on the strangest moment in the first 5 s, an open loop every 30-45 s (CLAUDE.md).
- Chapters: Case file → The trick → How it reaches you today → Prescription → "That'll be fifty euros." → End-Screen Bridge.
- Picture: real 4K B-roll per sentence (`scripts/broll.py --size 1920x1080`), Wikimedia Commons for history,
  AI shots only for 2-4 key moments, Dr. Byte (idle clip, lip-synced where GPU quota allows) at the start
  of each chapter and the end; on-screen cards for key facts, sources in the description.
- Voice: Brian (default in `scripts/voiceover.py`), flowing speech. Audio pass mandatory.
- After publishing: cut 3-5 Shorts (`scripts/make_shorts.py`) for the following week.
