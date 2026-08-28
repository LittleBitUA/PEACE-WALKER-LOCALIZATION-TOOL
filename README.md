# Peace Walker Localization Tool

**Work in progress.** A tool for localizing **METAL GEAR SOLID: Peace Walker — Master Collection Version** into your language.

Made in Ukraine 🇺🇦 by **Dmytro Bidlov** — [Little Bit Team](https://t.me/LittleBitUA)

> *(Українською — [нижче](#peace-walker-localization-tool-ua).)*

---

## What it does

| | |
|---|---|
| **Text** | Unpacks every `.olang` language table into one editable `.txt`, and packs a translated `.txt` back into re-encrypted `.olang` files. |
| **Textures** | Unpacks the `.txp` texture packages, the `FONT/*.xpr` glyph sheets, and the `STAGEDAT.PDT` container. |

The interface is available in **English and Ukrainian**.

### Text

Press **Unpack text** and you get a single file in the output folder:

```
### 1  — OLANG/MLG/0005ee2f/0001/en · AI Weapon Voices
AI Weapon Voices
```

Translate the line **below** each `###` header and leave the header alone — it
carries the write-back address. Blocks you do not touch are skipped, so a
partial translation is perfectly fine.

Then press **Pack** and pick your file. Only the entries you actually changed
are written, into `output/packed/`. **Nothing is copied into the game** —
installing is a deliberate, separate step you take yourself.

*Only entries whose language list contains `en` need translating; the rest are
the French, German, Italian, Japanese and Spanish columns. `EXLANG` is a
Spanish-only overlay and contains no English at all.*

### Textures

Textures come out as `.dds`, plus a readable `.png` for every sheet that looks
like a font, and a `contents.tsv` index in each folder.

---

## Running it

Download the release and run `PeaceWalkerLocalizationTool.exe`. Nothing to
install.

The game is found automatically in your Steam libraries; if it is somewhere
unusual, just point the **Game folder** field at `…/MGS_PW/mgspw`.

### From source

```
pip install numpy pillow lz4
python pw_studio.py
```

Python 3.10+.

---

## Status

Working:

- the Master Collection encryption layer, both directions, byte-exact
- `.olang` text: full read/write, verified byte-identical round trip on all 17 files
- `.txp` texture packages
- `FONT/*.xpr` glyph sheets (Xbox 360 XPR2 bundles)
- `.PDT` containers, including `STAGEDAT.PDT` (557/557 entries)

Not done yet:

- **no Cyrillic in the fonts.** Neither font system ships a single Cyrillic
  glyph, so Ukrainian and other Cyrillic-script text will render as empty
  boxes until glyphs are added. There is room in the atlases and free slots in
  the character map, so this is data work, not an engine patch.
- font rebuilding is not in the GUI yet
- the glyph rectangle table for the in-container UI fonts is not fully mapped

---

## Credits and licence

Made in Ukraine by **Dmytro Bidlov** ([Little Bit Team](https://t.me/LittleBitUA)).

Released under the MIT licence — see [LICENSE](LICENSE).

This project ships **no game data**. It is an independent tool; Metal Gear
Solid and Peace Walker are trademarks of Konami. Not affiliated with or
endorsed by Konami.

---
---

<a name="peace-walker-localization-tool-ua"></a>

# Peace Walker Localization Tool (українською)

**У розробці.** Програма для локалізації **METAL GEAR SOLID: Peace Walker — Master Collection Version** вашою мовою.

Зроблено в Україні 🇺🇦 **Дмитром Бидловим** — [Little Bit Team](https://t.me/LittleBitUA)

---

## Що вміє

| | |
|---|---|
| **Текст** | Розпаковує всі мовні таблиці `.olang` в один текстовий файл для редагування і запаковує перекладений файл назад у зашифровані `.olang`. |
| **Текстури** | Розпаковує пакети текстур `.txp`, шрифтові аркуші `FONT/*.xpr` і контейнер `STAGEDAT.PDT`. |

Інтерфейс — **англійською та українською**.

### Текст

Натисни **Розпакувати текст** — і в теці результату з'явиться один файл:

```
### 1  — OLANG/MLG/0005ee2f/0001/en · AI Weapon Voices
AI Weapon Voices
```

Перекладай рядок **під** кожним заголовком `###`, а сам заголовок не чіпай — у
ньому адреса для зворотного запису. Блоки, яких ти не торкався, пропускаються,
тож частковий переклад цілком нормальний.

Далі натисни **Запакувати** і вкажи свій файл. Записуються лише ті рядки, які ти
справді змінив, у теку `output/packed/`. **У гру нічого не копіюється** —
встановлення це окремий свідомий крок, який ти робиш сам.

*Перекладати треба лише записи, у яких серед мов є `en`; решта — це колонки
французької, німецької, італійської, японської та іспанської. `EXLANG` — це
іспанський оверлей, англійської там немає взагалі.*

### Текстури

Текстури зберігаються як `.dds`, а для кожного аркуша, схожого на шрифт, ще й
читабельний `.png`. Опис вмісту — у `contents.tsv` у кожній теці.

---

## Як запустити

Завантаж реліз і запусти `PeaceWalkerLocalizationTool.exe`. Встановлювати
нічого не треба.

Гра знаходиться автоматично у твоїх бібліотеках Steam; якщо вона лежить
десь незвично, просто вкажи в полі **Тека гри** шлях до `…/MGS_PW/mgspw`.

### З вихідного коду

```
pip install numpy pillow lz4
python pw_studio.py
```

Потрібен Python 3.10 або новіший.

---

## Стан робіт

Працює:

- шифрування Master Collection в обидва боки, побайтово точно
- текст `.olang`: повне читання й запис, перезбирання перевірено на всіх 17 файлах
- пакети текстур `.txp`
- шрифтові аркуші `FONT/*.xpr` (пакунки Xbox 360 XPR2)
- контейнери `.PDT`, зокрема `STAGEDAT.PDT` (557 із 557 записів)

Ще не зроблено:

- **у шрифтах немає кирилиці.** У жодній зі шрифтових систем гри немає жодної
  кириличної літери, тож український та будь-який інший кириличний текст
  показуватиметься порожніми квадратиками, доки гліфи не додано. Місце в
  атласах і вільні комірки в таблиці символів є, тож це робота з даними, а не
  патч рушія.
- перезбирання шрифтів ще не додане в інтерфейс
- таблиця прямокутників гліфів для UI-шрифтів усередині контейнерів розібрана не повністю

---

## Автор і ліцензія

Зроблено в Україні **Дмитром Бидловим** ([Little Bit Team](https://t.me/LittleBitUA)).

Ліцензія MIT — див. [LICENSE](LICENSE).

Проєкт **не містить жодних ігрових даних**. Це незалежний інструмент; Metal
Gear Solid і Peace Walker — торговельні марки Konami. Проєкт не пов'язаний з
Konami і не схвалений нею.
