# סיכומי מורנו

סיכומי מקורות לשיעורי "מורנו" של ארץ חמדה, בלשון תלמיד. אינם פסק הלכה.

- הלכות שבת – יחידות 1–73 (`shabbat.html`)
- הלכות תפילה – יחידות 1–18 (`tefila.html`)
- הלכות ברכות – יחידות 1–18 (`berachot.html`)
- הלכות שמיטה – יחידות 1–25 (`shmita.html`)

בסוף כל יחידה (חוץ משבת 14, 42 ו-63, תפילה 7 ו-8, ברכות 4, 5, 7, 9, 10 ו-12–18 ושמיטה 1, 15, 18, 22, 24 ו-25, שאין להן דף הרחבות) יש סיכום של דף ההרחבות: כל שאלה לפי הסדר, בכפתור נפתח/נסגר, עם "פתח הכל".

בהלכות שבת, תפילה, ברכות ושמיטה יש בכל יחידה תרשימי מחלוקת (1–3): השאלה, השיטות, הנפקא מינות לכל שיטה, ו"למעשה". כל תרשים בסוף הפרק שהוא מסכם. הנתונים ב-`fc/data/uNN.json` (שבת) וב-`fc/tefila/uNN.json` (תפילה) וב-`fc/berachot/uNN.json` (ברכות) וב-`fc/shmita/uNN.json` (שמיטה), ונבנים לדף עם `python3 fc/gen.py shabbat.html fc/data` / `python3 fc/gen.py tefila.html fc/tefila` / `python3 fc/gen.py berachot.html fc/berachot` / `python3 fc/gen.py shmita.html fc/shmita`.
כל התרשימים מרוכזים גם בדפים `shabbat-charts.html` ו-`tefila-charts.html` ו-`berachot-charts.html` ו-`shmita-charts.html` (קישור מדף הבית ומראש דף השבת), שנבנה עם `python3 fc/gallery.py shabbat.html fc/data shabbat-charts.html "הלכות שבת"`.

- `index.html` – דף הבית: בחירת נושא (קישורים ישנים `#sN` מועברים ל-`shabbat.html`).
- `shabbat.html`, `tefila.html`, `berachot.html`, `shmita.html` – כל נושא בקובץ אחד.
- `manifest.webmanifest`, `apple-touch-icon.png`, `icon-512.png` – התקנה כאפליקציה (iPad/iPhone: שיתוף ← "הוסף למסך הבית").
- "שאלו את Claude" – עמודי שאלות ותשובות ב-Claude שעונים רק מתוך הסיכומים: שבת – https://claude.ai/artifact/XhovTnbCtP9eJPWAX5ao7U ; תפילה – https://claude.ai/artifact/QMuk4db4TEuEh9mTSwztja ; שמיטה – https://claude.ai/artifact/P9kNpPjL2mpyfB9Kd5DRyz

פריסה ב-Cloudflare: Framework preset – None · Build command – ריק · Build output directory – `/`
