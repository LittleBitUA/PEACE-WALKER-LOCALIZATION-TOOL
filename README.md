# Peace Walker Localization Tool

**Work in progress.** A tool for localizing **METAL GEAR SOLID: Peace Walker — Master Collection Version** into your language.

Made in Ukraine 🇺🇦 by **Dmytro Bidlov** — [Little Bit Team](https://t.me/LittleBitUA)

> *(Українською — [нижче](#peace-walker-localization-tool-ua).)*

---

## Running it

Download the release, run `PeaceWalkerLocalizationTool.exe`. Nothing to
install, no Python needed. The game is found automatically in your Steam
libraries; if it sits somewhere unusual, point the **Game folder** field at
`…/MGS_PW/mgspw`.

From source:

```
pip install numpy pillow lz4
python src/pw_studio.py
```

Python 3.10+. Build the executable with `python build.py`.

---

## What it does

### Text

**Unpack text** reads every `.olang` language table, decrypts it, and writes one
editable file:

```
### 1  — OLANG/MLG/0005ee2f/0001/en · AI Weapon Voices
AI Weapon Voices
```

Translate the line **below** each `###` header and leave the header alone — it
carries the write-back address (`OLANG/<folder>/<file>/<pool index>/<languages>`).

**Pack** applies it back and re-encrypts. Blocks you did not touch are skipped,
so a partial translation is fine, and untouched entries stay byte-identical.
**Nothing is written into the game folder** — installing is a separate step you
take yourself.

The game ships six languages: English, French, German, Italian, Japanese,
Spanish. The **English entries only** checkbox is on by default; the filter is
exact, not guesswork, because every string reference stores its language
explicitly (see [docs/FORMATS.md §5](docs/FORMATS.md)).

### Textures

Unpacks the `.txp` texture packages, the `FONT/*.xpr` glyph sheets and the
`STAGEDAT.PDT` container.

`STAGEDAT.PDT` is followed all the way down. An entity is not a texture — the
pictures sit three levels in (`.PDT` entity → QAR sub-archive → `.txp` member →
DDS), so unpacking it yields **142 sub-archives and 9 743 textures**, not 557
opaque blobs.

Textures are written as **`.dds`, byte-for-byte as they sit in the game** —
verified identical on all 84 textures of `008299c5.txp`. Alongside each sheet
that looks like a font you also get a `__INK.png`: that is **not** game data,
it is a preview this tool renders so you can actually see the glyphs, because
the originals are white on transparent and look like a blank page in any
viewer. Each folder gets a `contents.tsv` index.

---

## Project layout

```
build.py              builds the one-file executable with PyInstaller
docs/FORMATS.md       the full write-up of every format, in English and Ukrainian
src/
    pw_studio.py      the GUI — the only entry point
    pwpaths.py        finds the game in your Steam libraries; picks the output folder
    pwcrypt.py        the Master Collection cipher, both directions
    olang.py          the .olang text tables: read, write, export, apply a translation
    pdt.py            the .PDT container: header, tables, per-entity decryption
    pdt_unpack.py     unpacks a whole .PDT (STAGEDAT and the rest)
    qar.py            the QAR sub-archives found inside .PDT entries
    txp_unpack.py     the .txp texture packages
    pwfont.py         the FONT/*.xpr glyph sheets: atlas, character map, glyph records
    pwfont_unpack.py  dumps a font to atlas, glyph PNGs, charmap and coverage
    pwtex.py          DDS mip arithmetic, BC1/BC3 decoding, glyph-grid detection
```

Every module also runs standalone from the command line — `python src/olang.py
export`, `python src/qar.py list <file>`, and so on.

---

## How the formats work

The full technical write-up, with function addresses and structure layouts, is
in **[docs/FORMATS.md](docs/FORMATS.md)**. The short version:

**The cipher.** Every asset is wrapped in one symmetric stream cipher keyed by
the *file name* — MT19937 seeded the 1998 way, twisted immediately, first five
words skipped, each dword XORed with the keystream and `0xB9D3018F`. Two things
bite here: a naively vectorised MT twist silently corrupts 169 of every 624
words in one contiguous run, and the keystream **restarts on every read**, which
is what hides the `.PDT` payloads.

**Names.** Almost nothing is stored by name; a 24-bit rotate-and-add hash is
used instead. It resolves every archive on disk — `STAGEDAT.PDT` → `009645fa.PDT`,
`BGM.PDT` → `0001112d.PDT`, and so on, eight for eight.

**`.PDT`.** Three layers. Magic `0x007A7E9C` proves a good decrypt. The second
layer is one of two ciphers chosen by `HashKey2` — a plain byte XOR, or an LCG
— and the third is per-entity zlib. `STAGEDAT.PDT` unpacks 557 of 557 entries,
each inflating to exactly its declared size.

**`.olang`.** A six-language string pool addressed by those 24-bit hashes.
Round trip is byte-exact on all 17 shipped files.

**Fonts.** The game has **three** separate font systems: `FONT/*.xpr` for
subtitles (Xbox 360 XPR2 bundles with a Unicode-indexed character map),
`db_font`/`fontprint` inside `STAGEDAT.PDT`, and DDS atlases in the `.txp`
packages.

---

## Status

Working: the cipher both ways; `.olang` read/write with a byte-exact round
trip; `.txp`, `.xpr` and `.PDT` unpacking.

Not done yet:

- **no Cyrillic in the fonts.** Not one glyph, in any of the three systems, so
  Ukrainian and other Cyrillic-script text renders as empty boxes until glyphs
  are added. There is free atlas space and 64 917 empty character-map slots, so
  this is data work rather than an engine patch — it is simply not written yet.
- no font editor in the GUI
- the glyph rectangle table for the in-container UI fonts is not fully mapped

---

## Credits and licence

Made in Ukraine by **Dmytro Bidlov** ([Little Bit Team](https://t.me/LittleBitUA)).
MIT licence — see [LICENSE](LICENSE).

This project ships **no game data**. Metal Gear Solid and Peace Walker are
trademarks of Konami; this tool is independent and not endorsed by Konami.

---
---

<a name="peace-walker-localization-tool-ua"></a>

# Peace Walker Localization Tool (українською)

**У розробці.** Програма для локалізації **METAL GEAR SOLID: Peace Walker — Master Collection Version** вашою мовою.

Зроблено в Україні 🇺🇦 **Дмитром Бидловим** — [Little Bit Team](https://t.me/LittleBitUA)

---

## Як запустити

Завантаж реліз і запусти `PeaceWalkerLocalizationTool.exe`. Встановлювати
нічого не треба, Python не потрібен. Гра знаходиться автоматично у твоїх
бібліотеках Steam; якщо вона лежить десь незвично, вкажи в полі **Тека гри**
шлях до `…/MGS_PW/mgspw`.

З вихідного коду:

```
pip install numpy pillow lz4
python src/pw_studio.py
```

Потрібен Python 3.10 або новіший. Зібрати exe: `python build.py`.

---

## Що вміє

### Текст

**Розпакувати текст** читає всі мовні таблиці `.olang`, розшифровує їх і
складає один файл для редагування:

```
### 1  — OLANG/MLG/0005ee2f/0001/en · AI Weapon Voices
AI Weapon Voices
```

Перекладай рядок **під** кожним заголовком `###`, а сам заголовок не чіпай — у
ньому адреса для зворотного запису (`OLANG/<тека>/<файл>/<індекс у пулі>/<мови>`).

**Запакувати** застосовує переклад назад і зашифровує. Блоки, яких ти не
торкався, пропускаються, тож частковий переклад цілком нормальний, а незаймані
рядки лишаються байт у байт. **У теку гри нічого не записується** —
встановлення це окремий крок, який ти робиш сам.

У грі шість мов: англійська, французька, німецька, італійська, японська,
іспанська. Галочка **«Лише англійські записи»** увімкнена за замовчуванням, і
фільтр цей точний, а не на око: кожне посилання на рядок зберігає свою мову
явно (див. [docs/FORMATS.md §5](docs/FORMATS.md)).

### Текстури

Розпаковує пакети `.txp`, шрифтові аркуші `FONT/*.xpr` і контейнер
`STAGEDAT.PDT`.

`STAGEDAT.PDT` розбирається до самого дна. Запис — це ще не текстура: картинки
лежать на три рівні глибше (запис `.PDT` → підархів QAR → член `.txp` → DDS),
тож на виході **142 підархіви і 9 743 текстури**, а не 557 незрозумілих блобів.

Текстури зберігаються як **`.dds`, байт у байт такими, як вони лежать у грі** —
перевірено на всіх 84 текстурах `008299c5.txp`. Поруч із кожним аркушем, схожим
на шрифт, з'являється ще `__INK.png`: це **не** ігровий файл, а прев'ю, яке
малює сама програма, щоб гліфи було видно — бо оригінали білі на прозорому і в
будь-якому переглядачі виглядають як порожня сторінка. У кожній теці є опис
вмісту `contents.tsv`.

---

## Структура проєкту

```
build.py              збирає однофайловий exe через PyInstaller
docs/FORMATS.md       повний розбір усіх форматів, англійською та українською
src/
    pw_studio.py      графічний інтерфейс — єдина точка входу
    pwpaths.py        шукає гру в бібліотеках Steam; обирає теку результату
    pwcrypt.py        шифр Master Collection в обидва боки
    olang.py          текстові таблиці .olang: читання, запис, експорт, застосування перекладу
    pdt.py            контейнер .PDT: заголовок, таблиці, розшифрування записів
    pdt_unpack.py     розпаковує весь .PDT (STAGEDAT та інші)
    qar.py            підархіви QAR усередині записів .PDT
    txp_unpack.py     пакети текстур .txp
    pwfont.py         шрифтові аркуші FONT/*.xpr: атлас, таблиця символів, записи гліфів
    pwfont_unpack.py  вивантажує шрифт в атлас, PNG гліфів, таблицю символів і покриття
    pwtex.py          арифметика мипів DDS, декодування BC1/BC3, пошук сітки гліфів
```

Кожен модуль працює і окремо з командного рядка — `python src/olang.py export`,
`python src/qar.py list <файл>` тощо.

---

## Як влаштовані формати

Повний технічний розбір, з адресами функцій і розкладками структур, — у
**[docs/FORMATS.md](docs/FORMATS.md)**. Коротко:

**Шифр.** Кожен ассет загорнутий в один симетричний потоковий шифр, ключем
якого є *ім'я файлу*: MT19937 із засівом за схемою 1998 року, одразу скручений,
перші п'ять слів пропущено, кожне слово XOR-иться з потоком і `0xB9D3018F`. Тут
дві пастки: наївно векторизований скрут MT тихо псує 169 слів із кожних 624
суцільним блоком, а сам потік **перезапускається на кожному читанні** — саме це
й ховає вміст `.PDT`.

**Імена.** Майже ніщо не зберігається під іменем — замість цього 24-бітний хеш
із зсувом і додаванням. Він розкриває всі архіви на диску: `STAGEDAT.PDT` →
`009645fa.PDT`, `BGM.PDT` → `0001112d.PDT` і так далі, вісім із восьми.

**`.PDT`.** Три шари. Магія `0x007A7E9C` підтверджує вдале розшифрування.
Другий шар — один із двох шифрів, який обирається за `HashKey2`: простий
побайтовий XOR або LCG. Третій — zlib на кожен запис. `STAGEDAT.PDT`
розпаковується повністю: 557 із 557 записів, кожен рівно в оголошений розмір.

**`.olang`.** Пул рядків на шість мов, адресований тими самими 24-бітними
хешами. Перезбирання побайтово точне на всіх 17 файлах.

**Шрифти.** У грі **три** окремі шрифтові системи: `FONT/*.xpr` для субтитрів
(пакунки Xbox 360 XPR2 з таблицею символів за Unicode), `db_font`/`fontprint`
усередині `STAGEDAT.PDT` і DDS-атласи в пакетах `.txp`.

---

## Стан робіт

Працює: шифр в обидва боки; читання й запис `.olang` із побайтово точним
перезбиранням; розпакування `.txp`, `.xpr` і `.PDT`.

Ще не зроблено:

- **у шрифтах немає кирилиці.** Жодної літери, в жодній із трьох систем, тож
  український та будь-який інший кириличний текст показуватиметься порожніми
  квадратиками, доки гліфи не додано. Вільне місце в атласах і 64 917 порожніх
  комірок у таблиці символів є, тож це робота з даними, а не патч рушія — її
  просто ще не написано.
- редактора шрифтів в інтерфейсі немає
- таблиця прямокутників гліфів для UI-шрифтів усередині контейнерів розібрана не повністю

---

## Автор і ліцензія

Зроблено в Україні **Дмитром Бидловим** ([Little Bit Team](https://t.me/LittleBitUA)).
Ліцензія MIT — див. [LICENSE](LICENSE).

Проєкт **не містить жодних ігрових даних**. Metal Gear Solid і Peace Walker —
торговельні марки Konami. Проєкт незалежний і не схвалений Konami.
