# The channel
- Mavzu: kundalik narsalar qanday ishlaydi
- Who watches: 15-25 yoshlilar, ingliz tilida ko'radiganlar (avval: o'zbek yoshlari)
- Language: faqat inglizcha (egasining qarori, 2026-12-31); ssenariy egasiga o'zbekcha tarjimasi bilan ko'rsatiladi
- What each video gives them: bitta oddiy narsaning siri; bugun ishlatsa yoki do'stiga aytib bersa bo'ladi
- What it leads to (a site, a bot, nothing yet): hozircha hech narsa
- Characters and their look (docs/cast.png; qavsda dvigateldagi nomi):
  - Temur (aziz): jingalak jigarrang soch, yashil ko'z, sariq yo'l-yo'l sviter, zaytun shim, qizil krossovka
  - Lola (malika): malla kalta soch, marjon rang soch tasmasi, binafsha sviter, oq shim, sariq krossovka
  - Usta Botir (examiner): oppoq soch va mo'ylov, dumaloq tilla ko'zoynak, yashil-moviy kardigan, marjon rang kapalak galstuk
  - Nilufar opa (ona): tepaga tugilgan soch, oq kardigan, yashil-moviy atlas ko'ylak, yashil sirg'a, qizil tufli
- Video uzunligi: 40-70 soniya (egasining talabi)
- Voice: Charon (birinchi filmda tasdiqlanadi)
- Publishing hour: har kuni 18:00, Toshkent
- Never: egasidan so'ramasdan internetga yuklanmaydi; topilmagan raqam o'ylab topilmaydi; TestDay qahramonlari ko'rinishi ishlatilmaydi

## Long videos (20+ minutes, from the celebrity-greetings film on)
- Horizontal 1920x1080, paper collage, not 3D: `long/<name>/`. `script.txt` holds everything: one line per sentence, `text ~ pictures`, shots split by ` / `, `*words*` land as paper strips.
- Steps: `voice.py` (9 requests) -> `align.py` -> `build.py` -> `props.py <emoji folder>` -> `poses.sh` -> `sound.py` -> `full.sh <work folder>` (background, about 30 min). `render.js <out> 0 0 t,t,t` gives stills.
- Emoji folder: `npm i @lobehub/fluent-emoji-3d` (MIT), `node_modules/@lobehub/fluent-emoji-3d/assets`.

## Pictures in long videos (owner's rule, January 2027)
- Show the real thing. When the voice says "air kiss", the viewer sees real famous people air kissing. Cartoons only for jokes and for Temur's story.
- Steps after `build.py`: `real/collect.py` (searches Wikimedia Commons, free licences only) -> `real/sheet.py` (look and choose) -> `real/media.txt` (one line per photo or clip) -> `real/prep.py` -> `real/cut.txt` (which picture on which sentence) -> `recut.py` -> `stills.sh` -> `sound.py` -> `credits.py` -> `full2.sh`.
- Name people only when the photo's own title or category names them. Every picture has its author on screen and in the pinned comment.
- YouTube moments: the owner sends the clip; it is used short, without its sound, under our own explanation, with its source on screen. Selectively, not everywhere.
- **Few zooms (owner's rule):** pictures stand still or glide a few pixels sideways. No zoom-in, no zoom punch on a cut, no pumping words. A closer crop is a straight cut, and only with a yellow circle on the detail (about 10 in a 22 minute film). Maps keep one size and one place.
- Music in long films: real tracks by Kevin MacLeod (`music.py`, CC BY 4.0), one per chapter, quieter under the voice. His credit lines must be in the description.
- Sound effects: real recordings in `sfx/real/` (all CC0, list in its `SOURCES.md`). Camera click = photos, paper = prints and words, few whooshes. Gumroad packs need the owner to download them (human check and an email at the checkout); read the licence, and do not commit packs that forbid sharing: this repo is public.
- YouTube files cannot be downloaded from the cloud session.
