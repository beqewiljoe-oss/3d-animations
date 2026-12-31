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
