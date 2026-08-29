#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""Peace Walker Localization Studio - a GUI for the MGS: Peace Walker
(PC, Master Collection Vol.2) text and texture pipeline.

    python pw_studio.py

TEXT      unpack every .olang to one editable .txt, and pack a translated
          .txt back into .olang (re-encrypted, ready for the game)
TEXTURES  unpack the .txp texture packages, the FONT/*.xpr sheets and the
          STAGEDAT.PDT container

Made by Dmytro Bidlov ("Little Bit Team") - https://t.me/LittleBitUA
"""
from __future__ import annotations

import os
import queue
import sys

import pwpaths
import threading
import traceback
import webbrowser

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

APP = 'Peace Walker Localization Studio'
VERSION = '1.3'
CREDIT_URL = 'https://t.me/LittleBitUA'
CREDIT_TEXT = 'Made by Dmytro Bidlov ("Little Bit Team")'

DEFAULT_GAME = pwpaths.find_game() or ''
DEFAULT_WORK = pwpaths.default_output()


# --------------------------------------------------------------------------
# strings - English and Ukrainian only
# --------------------------------------------------------------------------

L = {
    'en': {
        'title': APP,
        'tab_text': 'Text',
        'tab_tex': 'Textures',
        'game': 'Game folder',
        'work': 'Output folder',
        'browse': 'Browse...',
        'lang': 'Language',
        'unpack_text': 'Unpack text  →  .txt',
        'pack_text': 'Pack  .txt  →  .olang',
        'unpack_text_hint':
            'Reads every .olang in MLG\\Text and EXLANG\\Text, decrypts it and '
            'writes one editable file. Translate the lines under each "###" '
            'header and keep the header untouched.',
        'pack_text_hint':
            'Applies a translated .txt back to the .olang files and re-encrypts '
            'them. Only entries you actually changed are written. Nothing is '
            'copied into the game - the result lands in the output folder.',
        'pick_txt': 'Choose the translated .txt',
        'unpack_txp': 'Unpack .txp textures',
        'unpack_xpr': 'Unpack FONT\\*.xpr',
        'unpack_pdt': 'Unpack STAGEDAT.PDT  (slow, ~1.3 GB)',
        'pack_txp': 'Pack .txp textures  →  game files',
        'tab_slot': 'Story text',
        'slot_unpack': 'Extract story text  →  .txt',
        'slot_pack': 'Put translation back  →  DAT + KEY',
        'slot_hint':
            'The shipped .olang files hold only the peripheral text - options, '
            'lobby, errors. The story itself lives in SLOT.DAT (002aba34.DAT), '
            'as 4458 olang files inside 2137 compressed blocks: about 10 000 '
            'English lines, including every subtitle.',
        'slot_pack_hint':
            'Only blocks whose text changed are rewritten; the KEY is copied '
            'byte for byte so every block identity stays stock. Copy BOTH '
            'files into the game folder - a DAT from one build with a KEY '
            'from another loses resources.',
        'tab_font': 'Fonts',
        'font_scan': 'Scan every font  →  catalogue + PNG',
        'font_gen': 'Type Cyrillic into the fonts',
        'font_import': 'Import edited PNG  →  atlas',
        'font_menu_ttf': 'Menu / UI face',
        'font_sub_ttf': 'Subtitle face',
        'font_deep': 'Also scan inside SLOT.DAT (slow, 215 more sheets)',
        'font_hint':
            'The fonts are textures, and there are hundreds of them across four containers: ~159 sheets in Text (.txp), 2 XPR2 faces in FONT (the subtitles), and 215 more inside SLOT.DAT. The caps UI face is duplicated byte-for-byte across FOUR packages - all of them are patched, or the game loads an untouched copy.',
        'font_gen_hint':
            'Renders the alphabet at one shared scale and writes it into the '
            'free cells, re-encoding only the 4x4 blocks each glyph covers - '
            'every other block keeps its stock bytes. The engine masks a code '
            'point to one byte, so text stored with these bytes renders as '
            'Ukrainian with no executable patch.',
        'tab_arch': 'Archives',
        'unpack_all_pdt': 'Unpack every .PDT  (STAGEDAT, BGM, VOICE)',
        'arch_hint':
            'The .PDT containers hold the stage data and the streamed audio. '
            'STAGEDAT is followed all the way down to the textures; the others '
            'are written out entity by entity.',
        'decrypt_file': 'Decrypt a file  →  plain',
        'encrypt_file': 'Encrypt a file  →  game format',
        'crypt_hint':
            'The Master Collection cipher, on any single asset. It is keyed by '
            'the FILE NAME, so keep the name when you put a file back. The '
            'cipher is symmetric, so these two are the same operation.',
        'verify': 'Self-test: decrypt and re-encrypt every asset',
        'verify_hint':
            'Reads every .olang, .txp and .xpr the game ships, decrypts it and '
            'encrypts it again, and checks the result is byte-identical to the '
            'original. Writes nothing. This is the proof that repacking is lossless.',
        'pick_any': 'Choose a file',
        'pack_hint':
            'Puts edited .dds back into the .txp packages. A replacement must '
            'keep the original size and format - the game addresses textures by '
            'offset, so anything else would corrupt the package and is refused. '
            'Results go to the output folder, never into the game.',
        'tex_hint':
            'Textures come out as .dds, plus a readable .png for every sheet '
            'that looks like a font. See contents.tsv in each folder.',
        'busy': 'Working...',
        'done': 'Done',
        'failed': 'Failed',
        'no_game': 'Game folder not found:\n%s',
        'no_file': 'File not found:\n%s',
        'en_only': 'English entries only  (fr / ge / it / jp / sp are the other columns)',
        'skipped_other': 'skipped %d entries in other languages',
        'skipped_empty': 'skipped %d empty entries (nothing to translate)',
        'clear': 'Clear log',
        'open_out': 'Open output folder',
        'ready': 'Ready.',
        'files': 'files',
        'strings': 'strings',
        'warn': 'warnings',
    },
    'uk': {
        'title': APP,
        'tab_text': 'Текст',
        'tab_tex': 'Текстури',
        'game': 'Тека гри',
        'work': 'Тека результату',
        'browse': 'Огляд...',
        'lang': 'Мова',
        'unpack_text': 'Розпакувати текст  →  .txt',
        'pack_text': 'Запакувати  .txt  →  .olang',
        'unpack_text_hint':
            'Читає всі .olang з MLG\\Text та EXLANG\\Text, розшифровує їх і '
            'складає один файл для редагування. Перекладай рядки під кожним '
            'заголовком "###", а сам заголовок не чіпай.',
        'pack_text_hint':
            'Застосовує перекладений .txt назад до .olang і зашифровує їх. '
            'Записуються лише ті рядки, які ти справді змінив. У гру нічого не '
            'копіюється — результат лягає в теку результату.',
        'pick_txt': 'Вибери перекладений .txt',
        'unpack_txp': 'Розпакувати текстури .txp',
        'unpack_xpr': 'Розпакувати FONT\\*.xpr',
        'unpack_pdt': 'Розпакувати STAGEDAT.PDT  (повільно, ~1,3 ГБ)',
        'pack_txp': 'Запакувати текстури .txp  →  файли гри',
        'tab_slot': 'Сюжетний текст',
        'slot_unpack': 'Витягти сюжетний текст  →  .txt',
        'slot_pack': 'Повернути переклад  →  DAT + KEY',
        'slot_hint':
            'Файли .olang, що йдуть у комплекті, містять лише периферійний '
            'текст - опції, лобі, помилки. Сам сюжет лежить у SLOT.DAT '
            '(002aba34.DAT): 4458 olang-файлів у 2137 стиснених блоках, '
            'близько 10 000 англійських рядків, включно з усіма субтитрами.',
        'slot_pack_hint':
            'Перезаписуються лише блоки, де змінився текст; KEY копіюється '
            'байт у байт, тож ідентифікатори блоків лишаються стоковими. '
            'Копіюйте В ГРУ ОБИДВА файли - DAT від однієї збірки з KEY від '
            'іншої втрачає ресурси.',
        'tab_font': 'Шрифти',
        'font_scan': 'Знайти всі шрифти  →  каталог + PNG',
        'font_gen': 'Втайпити кирилицю у шрифти',
        'font_import': 'Імпортувати змінений PNG  →  атлас',
        'font_menu_ttf': 'Гарнітура меню / інтерфейсу',
        'font_sub_ttf': 'Гарнітура субтитрів',
        'font_deep': 'Шукати також усередині SLOT.DAT (повільно, ще 215 аркушів)',
        'font_hint':
            'Шрифти - це текстури, і їх сотні у чотирьох контейнерах: ~159 аркушів у Text (.txp), 2 гарнітури XPR2 у FONT (це субтитри), ще 215 усередині SLOT.DAT. Капсовий шрифт інтерфейсу лежить побайтово однаковим у ЧОТИРЬОХ пакетах - патчаться всі, інакше гра підвантажить недоторкану копію.',
        'font_gen_hint':
            'Малює абетку єдиним спільним масштабом і вписує у вільні комірки, '
            'перекодовуючи лише блоки 4x4 під кожним гліфом - решта блоків '
            'лишається стоковою. Рушій обрізає код символу до одного байта, '
            'тож текст із цими байтами показується українською без патчу exe.',
        'tab_arch': 'Архіви',
        'unpack_all_pdt': 'Розпакувати всі .PDT  (STAGEDAT, BGM, VOICE)',
        'arch_hint':
            'Контейнери .PDT містять дані сцен і потокове аудіо. STAGEDAT '
            'розбирається до самих текстур; решта вивантажується запис за '
            'записом.',
        'decrypt_file': 'Розшифрувати файл  →  відкритий',
        'encrypt_file': 'Зашифрувати файл  →  формат гри',
        'crypt_hint':
            'Шифр Master Collection на будь-якому окремому файлі. Ключем є '
            'ІМʼЯ ФАЙЛУ, тож повертаючи файл у гру, зберігай його назву. Шифр '
            'симетричний, тож обидві дії — це та сама операція.',
        'verify': 'Самоперевірка: розшифрувати й зашифрувати всі ассети',
        'verify_hint':
            'Читає всі .olang, .txp і .xpr, які постачає гра, розшифровує їх і '
            'шифрує назад, а тоді звіряє результат із оригіналом побайтово. '
            'Нічого не записує. Це і є доказ, що перезбирання не втрачає даних.',
        'pick_any': 'Вибери файл',
        'pack_hint':
            'Вставляє змінені .dds назад у пакети .txp. Заміна мусить зберегти '
            'початковий розмір і формат — гра адресує текстури за зсувом, тож '
            'будь-що інше зіпсувало б пакет, і такі файли відхиляються. '
            'Результат лягає в теку результату, у гру нічого не пишеться.',
        'tex_hint':
            'Текстури зберігаються як .dds, а для кожного аркуша, схожого на '
            'шрифт, ще й читабельний .png. Опис — у contents.tsv у кожній теці.',
        'busy': 'Працюю...',
        'done': 'Готово',
        'failed': 'Помилка',
        'no_game': 'Теку гри не знайдено:\n%s',
        'no_file': 'Файл не знайдено:\n%s',
        'en_only': 'Лише англійські записи  (fr / ge / it / jp / sp — це інші колонки)',
        'skipped_other': 'пропущено %d записів іншими мовами',
        'skipped_empty': 'пропущено %d порожніх записів (нема що перекладати)',
        'clear': 'Очистити журнал',
        'open_out': 'Відкрити теку результату',
        'ready': 'Готовий до роботи.',
        'files': 'файлів',
        'strings': 'рядків',
        'warn': 'попереджень',
    },
}


# --------------------------------------------------------------------------

class Studio(tk.Tk):
    def __init__(self):
        super().__init__()
        self.lang = 'uk'
        self.q: queue.Queue = queue.Queue()
        self.busy = False
        self._game_path = self._work_path = ''
        self._en_only = True
        self._busy_msg = self._done_msg = self._fail_msg = ''
        self._no_game_msg = self._no_file_msg = '%s'
        self.title('%s %s' % (APP, VERSION))
        self.geometry('880x620')
        self.minsize(760, 520)
        ico = pwpaths.resource('icon.ico')
        if ico:
            try:
                self.iconbitmap(default=ico)
            except tk.TclError:
                pass                    # a themed WM may refuse it; not fatal
        self._build()
        self.after(80, self._pump)

    # ---------------------------------------------------------------- ui --
    def t(self, k):
        return L[self.lang].get(k, k)

    def _build(self):
        style = ttk.Style(self)
        try:
            style.theme_use('vista')
        except tk.TclError:
            pass

        top = ttk.Frame(self, padding=(12, 10, 12, 4))
        top.pack(fill='x')
        self.lbl_game = ttk.Label(top, text=self.t('game'), width=16)
        self.lbl_game.grid(row=0, column=0, sticky='w')
        self.var_game = tk.StringVar(value=DEFAULT_GAME)
        ttk.Entry(top, textvariable=self.var_game).grid(row=0, column=1, sticky='ew', padx=6)
        self.btn_g = ttk.Button(top, text=self.t('browse'),
                                command=lambda: self._pick_dir(self.var_game))
        self.btn_g.grid(row=0, column=2)

        self.lbl_work = ttk.Label(top, text=self.t('work'), width=16)
        self.lbl_work.grid(row=1, column=0, sticky='w', pady=(6, 0))
        self.var_work = tk.StringVar(value=DEFAULT_WORK)
        ttk.Entry(top, textvariable=self.var_work).grid(row=1, column=1, sticky='ew',
                                                        padx=6, pady=(6, 0))
        self.btn_w = ttk.Button(top, text=self.t('browse'),
                                command=lambda: self._pick_dir(self.var_work))
        self.btn_w.grid(row=1, column=2, pady=(6, 0))
        top.columnconfigure(1, weight=1)

        lang = ttk.Frame(top)
        lang.grid(row=0, column=3, rowspan=2, padx=(14, 0))
        self.var_lang = tk.StringVar(value=self.lang)
        for code, name in (('uk', 'Українська'), ('en', 'English')):
            ttk.Radiobutton(lang, text=name, value=code, variable=self.var_lang,
                            command=self._relabel).pack(anchor='w')

        self.nb = ttk.Notebook(self, padding=(10, 6))
        self.nb.pack(fill='both', expand=True)

        # ---- text tab
        self.tab_text = ttk.Frame(self.nb, padding=12)
        self.nb.add(self.tab_text, text=self.t('tab_text'))
        self.b_unpack_text = ttk.Button(self.tab_text, text=self.t('unpack_text'),
                                        command=self.do_unpack_text, width=34)
        self.b_unpack_text.grid(row=0, column=0, sticky='w')
        self.h_unpack_text = ttk.Label(self.tab_text, text=self.t('unpack_text_hint'),
                                       wraplength=520, justify='left', foreground='#555')
        self.h_unpack_text.grid(row=0, column=1, sticky='w', padx=12)
        self.var_en_only = tk.BooleanVar(value=True)
        self.c_en_only = ttk.Checkbutton(self.tab_text, text=self.t('en_only'),
                                         variable=self.var_en_only)
        self.c_en_only.grid(row=1, column=0, columnspan=2, sticky='w', pady=(8, 0))
        ttk.Separator(self.tab_text).grid(row=2, column=0, columnspan=2,
                                          sticky='ew', pady=14)
        self.b_pack_text = ttk.Button(self.tab_text, text=self.t('pack_text'),
                                      command=self.do_pack_text, width=34)
        self.b_pack_text.grid(row=3, column=0, sticky='w')
        self.h_pack_text = ttk.Label(self.tab_text, text=self.t('pack_text_hint'),
                                     wraplength=520, justify='left', foreground='#555')
        self.h_pack_text.grid(row=3, column=1, sticky='w', padx=12)
        self.tab_text.columnconfigure(1, weight=1)

        # ---- story text tab (SLOT.DAT)
        self.tab_slot = ttk.Frame(self.nb, padding=12)
        self.nb.add(self.tab_slot, text=self.t('tab_slot'))
        self.b_slot_unpack = ttk.Button(self.tab_slot, text=self.t('slot_unpack'),
                                        command=self.do_slot_unpack, width=34)
        self.b_slot_unpack.grid(row=0, column=0, sticky='w')
        self.h_slot = ttk.Label(self.tab_slot, text=self.t('slot_hint'),
                                wraplength=520, justify='left', foreground='#555')
        self.h_slot.grid(row=0, column=1, sticky='w', padx=12)
        ttk.Separator(self.tab_slot).grid(row=1, column=0, columnspan=2,
                                          sticky='ew', pady=14)
        self.b_slot_pack = ttk.Button(self.tab_slot, text=self.t('slot_pack'),
                                      command=self.do_slot_pack, width=34)
        self.b_slot_pack.grid(row=2, column=0, sticky='w')
        self.h_slot_pack = ttk.Label(self.tab_slot, text=self.t('slot_pack_hint'),
                                     wraplength=520, justify='left', foreground='#555')
        self.h_slot_pack.grid(row=2, column=1, sticky='w', padx=12)
        self.tab_slot.columnconfigure(1, weight=1)

        # ---- textures tab
        self.tab_tex = ttk.Frame(self.nb, padding=12)
        self.nb.add(self.tab_tex, text=self.t('tab_tex'))
        self.b_txp = ttk.Button(self.tab_tex, text=self.t('unpack_txp'),
                                command=self.do_txp, width=34)
        self.b_txp.grid(row=0, column=0, sticky='w', pady=3)
        self.b_xpr = ttk.Button(self.tab_tex, text=self.t('unpack_xpr'),
                                command=self.do_xpr, width=34)
        self.b_xpr.grid(row=1, column=0, sticky='w', pady=3)
        self.b_pdt = ttk.Button(self.tab_tex, text=self.t('unpack_pdt'),
                                command=self.do_pdt, width=34)
        self.b_pdt.grid(row=2, column=0, sticky='w', pady=3)
        self.h_tex = ttk.Label(self.tab_tex, text=self.t('tex_hint'), wraplength=460,
                               justify='left', foreground='#555')
        self.h_tex.grid(row=0, column=1, rowspan=3, sticky='nw', padx=12)
        ttk.Separator(self.tab_tex).grid(row=3, column=0, columnspan=2,
                                         sticky='ew', pady=14)
        self.b_pack_txp = ttk.Button(self.tab_tex, text=self.t('pack_txp'),
                                     command=self.do_pack_txp, width=34)
        self.b_pack_txp.grid(row=4, column=0, sticky='w', pady=3)
        self.h_pack = ttk.Label(self.tab_tex, text=self.t('pack_hint'), wraplength=460,
                                justify='left', foreground='#555')
        self.h_pack.grid(row=4, column=1, sticky='nw', padx=12)
        self.tab_tex.columnconfigure(1, weight=1)

        # ---- fonts tab
        self.tab_font = ttk.Frame(self.nb, padding=12)
        self.nb.add(self.tab_font, text=self.t('tab_font'))
        self.b_font_scan = ttk.Button(self.tab_font, text=self.t('font_scan'),
                                      command=self.do_font_scan, width=34)
        self.b_font_scan.grid(row=0, column=0, sticky='w', pady=3)
        self.var_font_deep = tk.BooleanVar(value=False)
        self.c_font_deep = ttk.Checkbutton(self.tab_font, text=self.t('font_deep'),
                                           variable=self.var_font_deep)
        self.c_font_deep.grid(row=1, column=0, sticky='w')
        self.h_font = ttk.Label(self.tab_font, text=self.t('font_hint'),
                                wraplength=440, justify='left', foreground='#555')
        self.h_font.grid(row=0, column=1, rowspan=2, sticky='nw', padx=12)
        ttk.Separator(self.tab_font).grid(row=2, column=0, columnspan=2,
                                          sticky='ew', pady=14)

        # one typeface per role - the menu face and the subtitle face are
        # genuinely different designs, so they must be pickable separately
        self.var_ttf_menu = tk.StringVar(value=self._default_ttf())
        self.var_ttf_sub = tk.StringVar(value=self._default_ttf())
        for r, (lbl, var) in enumerate(
                (('font_menu_ttf', self.var_ttf_menu),
                 ('font_sub_ttf', self.var_ttf_sub))):
            row = 3 + r
            w = ttk.Label(self.tab_font, text=self.t(lbl), width=22)
            w.grid(row=row, column=0, sticky='w', pady=2)
            setattr(self, 'lbl_' + lbl, w)
            box = ttk.Frame(self.tab_font)
            box.grid(row=row, column=1, sticky='ew', padx=12)
            ttk.Entry(box, textvariable=var).pack(side='left', fill='x',
                                                  expand=True)
            ttk.Button(box, text=self.t('browse'), width=10,
                       command=lambda v=var: self._pick_ttf(v)).pack(side='left',
                                                                     padx=4)
        self.b_font_gen = ttk.Button(self.tab_font, text=self.t('font_gen'),
                                     command=self.do_font_gen, width=34)
        self.b_font_gen.grid(row=5, column=0, sticky='w', pady=(10, 3))
        self.b_font_import = ttk.Button(self.tab_font, text=self.t('font_import'),
                                        command=self.do_font_import, width=34)
        self.b_font_import.grid(row=6, column=0, sticky='w', pady=3)
        self.h_font_gen = ttk.Label(self.tab_font, text=self.t('font_gen_hint'),
                                    wraplength=440, justify='left', foreground='#555')
        self.h_font_gen.grid(row=5, column=1, rowspan=2, sticky='nw', padx=12)
        self.tab_font.columnconfigure(1, weight=1)

        # ---- archives tab
        self.tab_arch = ttk.Frame(self.nb, padding=12)
        self.nb.add(self.tab_arch, text=self.t('tab_arch'))
        self.b_all_pdt = ttk.Button(self.tab_arch, text=self.t('unpack_all_pdt'),
                                    command=self.do_all_pdt, width=42)
        self.b_all_pdt.grid(row=0, column=0, sticky='w', pady=3)
        self.h_arch = ttk.Label(self.tab_arch, text=self.t('arch_hint'), wraplength=400,
                                justify='left', foreground='#555')
        self.h_arch.grid(row=0, column=1, sticky='nw', padx=12)
        ttk.Separator(self.tab_arch).grid(row=1, column=0, columnspan=2,
                                          sticky='ew', pady=14)
        self.b_dec = ttk.Button(self.tab_arch, text=self.t('decrypt_file'),
                                command=lambda: self.do_crypt(True), width=42)
        self.b_dec.grid(row=2, column=0, sticky='w', pady=3)
        self.b_enc = ttk.Button(self.tab_arch, text=self.t('encrypt_file'),
                                command=lambda: self.do_crypt(False), width=42)
        self.b_enc.grid(row=3, column=0, sticky='w', pady=3)
        self.h_crypt = ttk.Label(self.tab_arch, text=self.t('crypt_hint'), wraplength=400,
                                 justify='left', foreground='#555')
        self.h_crypt.grid(row=2, column=1, rowspan=2, sticky='nw', padx=12)
        ttk.Separator(self.tab_arch).grid(row=4, column=0, columnspan=2,
                                          sticky='ew', pady=14)
        self.b_verify = ttk.Button(self.tab_arch, text=self.t('verify'),
                                   command=self.do_verify, width=42)
        self.b_verify.grid(row=5, column=0, sticky='w', pady=3)
        self.h_verify = ttk.Label(self.tab_arch, text=self.t('verify_hint'), wraplength=400,
                                  justify='left', foreground='#555')
        self.h_verify.grid(row=5, column=1, sticky='nw', padx=12)
        self.tab_arch.columnconfigure(1, weight=1)

        # ---- log
        bot = ttk.Frame(self, padding=(12, 0, 12, 10))
        bot.pack(fill='both', expand=True)
        self.log = tk.Text(bot, height=12, wrap='word', font=('Consolas', 9))
        sb = ttk.Scrollbar(bot, command=self.log.yview)
        self.log.configure(yscrollcommand=sb.set, state='disabled')
        self.log.pack(side='left', fill='both', expand=True)
        sb.pack(side='right', fill='y')

        bar = ttk.Frame(self, padding=(12, 0, 12, 4))
        bar.pack(fill='x')
        self.pb = ttk.Progressbar(bar, mode='determinate')
        self.pb.pack(side='left', fill='x', expand=True)
        self.b_clear = ttk.Button(bar, text=self.t('clear'), command=self._clear)
        self.b_clear.pack(side='left', padx=6)
        self.b_open = ttk.Button(bar, text=self.t('open_out'), command=self._open_out)
        self.b_open.pack(side='left')

        foot = ttk.Frame(self, padding=(12, 0, 12, 10))
        foot.pack(fill='x')
        self.credit = tk.Label(foot, text=CREDIT_TEXT, fg='#1a6fb5',
                               cursor='hand2', font=('Segoe UI', 9, 'underline'))
        self.credit.pack(side='right')
        self.credit.bind('<Button-1>', lambda e: webbrowser.open(CREDIT_URL))

        self.status = ttk.Label(foot, text=self.t('ready'), foreground='#555')
        self.status.pack(side='left')

    def _relabel(self):
        self.lang = self.var_lang.get()
        self.lbl_game.config(text=self.t('game'))
        self.lbl_work.config(text=self.t('work'))
        self.btn_g.config(text=self.t('browse'))
        self.btn_w.config(text=self.t('browse'))
        self.nb.tab(0, text=self.t('tab_text'))
        self.nb.tab(1, text=self.t('tab_slot'))
        self.nb.tab(2, text=self.t('tab_tex'))
        self.nb.tab(3, text=self.t('tab_font'))
        self.nb.tab(4, text=self.t('tab_arch'))
        self.b_font_scan.config(text=self.t('font_scan'))
        self.c_font_deep.config(text=self.t('font_deep'))
        self.b_font_import.config(text=self.t('font_import'))
        self.b_font_gen.config(text=self.t('font_gen'))
        self.h_font.config(text=self.t('font_hint'))
        self.h_font_gen.config(text=self.t('font_gen_hint'))
        self.lbl_font_menu_ttf.config(text=self.t('font_menu_ttf'))
        self.lbl_font_sub_ttf.config(text=self.t('font_sub_ttf'))
        self.b_slot_unpack.config(text=self.t('slot_unpack'))
        self.h_slot.config(text=self.t('slot_hint'))
        self.b_slot_pack.config(text=self.t('slot_pack'))
        self.h_slot_pack.config(text=self.t('slot_pack_hint'))
        self.b_all_pdt.config(text=self.t('unpack_all_pdt'))
        self.h_arch.config(text=self.t('arch_hint'))
        self.b_dec.config(text=self.t('decrypt_file'))
        self.b_enc.config(text=self.t('encrypt_file'))
        self.h_crypt.config(text=self.t('crypt_hint'))
        self.b_verify.config(text=self.t('verify'))
        self.h_verify.config(text=self.t('verify_hint'))
        self.b_unpack_text.config(text=self.t('unpack_text'))
        self.h_unpack_text.config(text=self.t('unpack_text_hint'))
        self.c_en_only.config(text=self.t('en_only'))
        self.b_pack_text.config(text=self.t('pack_text'))
        self.h_pack_text.config(text=self.t('pack_text_hint'))
        self.b_txp.config(text=self.t('unpack_txp'))
        self.b_xpr.config(text=self.t('unpack_xpr'))
        self.b_pdt.config(text=self.t('unpack_pdt'))
        self.h_tex.config(text=self.t('tex_hint'))
        self.b_pack_txp.config(text=self.t('pack_txp'))
        self.h_pack.config(text=self.t('pack_hint'))
        self.b_clear.config(text=self.t('clear'))
        self.b_open.config(text=self.t('open_out'))
        self.status.config(text=self.t('ready'))

    # ------------------------------------------------------------ helpers --
    def _pick_dir(self, var):
        d = filedialog.askdirectory(initialdir=var.get() or os.getcwd())
        if d:
            var.set(os.path.normpath(d))

    def _clear(self):
        self.log.configure(state='normal')
        self.log.delete('1.0', 'end')
        self.log.configure(state='disabled')

    def _open_out(self):
        d = self.var_work.get()
        os.makedirs(d, exist_ok=True)
        os.startfile(d) if hasattr(os, 'startfile') else None

    def say(self, msg):
        self.q.put(('log', msg))

    def prog(self, cur, total):
        self.q.put(('prog', (cur, total)))

    def _pump(self):
        try:
            while True:
                kind, payload = self.q.get_nowait()
                if kind == 'log':
                    self.log.configure(state='normal')
                    self.log.insert('end', payload + '\n')
                    self.log.see('end')
                    self.log.configure(state='disabled')
                elif kind == 'prog':
                    cur, total = payload
                    self.pb.configure(maximum=max(total, 1), value=cur)
                elif kind == 'spin':
                    if payload:
                        self.pb.configure(mode='indeterminate')
                        self.pb.start(30)
                    else:
                        self.pb.stop()
                        self.pb.configure(mode='determinate')
                elif kind == 'status':
                    self.status.config(text=payload)
                elif kind == 'done':
                    self.busy = False
                    for b in (self.b_unpack_text, self.b_pack_text,
                              self.b_txp, self.b_xpr, self.b_pdt, self.b_pack_txp,
                  self.b_all_pdt, self.b_dec, self.b_enc, self.b_verify):
                        b.state(['!disabled'])
        except queue.Empty:
            pass
        self.after(80, self._pump)

    def run(self, fn):
        if self.busy:
            return
        self.busy = True
        # Read the entry fields HERE, on the main thread. Tk variables must not
        # be touched from a worker - doing so raises "main thread is not in main
        # loop", sometimes immediately and sometimes only under load, which is
        # the worst kind of bug to ship.
        self._game_path = self.var_game.get()
        self._work_path = self.var_work.get()
        self._en_only = bool(self.var_en_only.get())
        self._font_deep = bool(self.var_font_deep.get())
        self._ttf_menu = self.var_ttf_menu.get().strip()
        self._ttf_sub = self.var_ttf_sub.get().strip()
        self._busy_msg = self.t('busy')
        self._done_msg = self.t('done')
        self._fail_msg = self.t('failed')
        self._no_game_msg = self.t('no_game')
        self._no_file_msg = self.t('no_file')
        for b in (self.b_unpack_text, self.b_pack_text,
                  self.b_txp, self.b_xpr, self.b_pdt, self.b_pack_txp,
                  self.b_all_pdt, self.b_dec, self.b_enc, self.b_verify):
            b.state(['disabled'])
        self.q.put(('status', self._busy_msg))

        def wrap():
            try:
                fn()
                self.q.put(('status', self._done_msg))
            except Exception as e:
                self.say('')
                self.say('%s: %s' % (self._fail_msg, e))
                for line in traceback.format_exc().splitlines():
                    self.say('    ' + line)
                self.q.put(('status', self._fail_msg))
            finally:
                self.q.put(('done', None))

        threading.Thread(target=wrap, daemon=True).start()

    def _game(self):
        g = self._game_path
        if not os.path.isdir(g):
            raise RuntimeError(self._no_game_msg % g)
        return g

    def _work(self):
        w = self._work_path
        os.makedirs(w, exist_ok=True)
        return w

    # ------------------------------------------------------------- fonts --
    def _default_ttf(self) -> str:
        for c in ('arialbd.ttf', 'arial.ttf', 'segoeui.ttf'):
            p = os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts', c)
            if os.path.isfile(p):
                return p
        return ''

    def _pick_ttf(self, var):
        p = filedialog.askopenfilename(
            title='Choose a .ttf with Cyrillic',
            initialdir=os.path.dirname(var.get()) or
            os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts'),
            filetypes=[('TrueType / OpenType', '*.ttf;*.otf'),
                       ('All files', '*.*')])
        if p:
            var.set(p)

    def do_font_scan(self):
        def job():
            import pwfonts
            out = os.path.join(self._work(), 'fonts')
            deep = self._font_deep
            self.say('scanning .txp packages and FONT\\*.xpr%s...'
                     % (' plus SLOT.DAT' if deep else ''))
            sheets = pwfonts.catalogue(self._game(), include_slot=deep,
                                       progress=lambda c, t: self.prog(c, t))
            tsv = pwfonts.write_catalogue(sheets, out)
            roles = {}
            for s in sheets:
                roles[s.role] = roles.get(s.role, 0) + 1
            self.say('%d font sheets: %s'
                     % (len(sheets), ', '.join('%s %d' % kv
                                               for kv in sorted(roles.items()))))
            dups = pwfonts.duplicate_groups(sheets)
            if dups:
                big = max(dups.values(), key=len)
                self.say('%d groups of identical sheets, biggest has %d copies'
                         % (len(dups), len(big)))
                self.say('   e.g. ' + ', '.join(s.label for s in big[:5]))
            n = pwfonts.dump_images(sheets, out,
                                    progress=lambda c, t: self.prog(c, t))
            self.say('%d PNG written; catalogue -> %s' % (n, tsv))
        self.run(job)

    def do_font_gen(self):
        def job():
            import pwfonts
            import pwfontatlas as FA
            out = os.path.join(self._work(), 'packed')
            menu_ttf, sub_ttf = self._ttf_menu, self._ttf_sub

            if menu_ttf and os.path.isfile(menu_ttf):
                self.say('menu face: %s' % os.path.basename(menu_ttf))
                self.say('searching every .txp package%s for the caps grid...'
                         % (' and SLOT.DAT' if self._font_deep else ''))
                r = pwfonts.install_everywhere(
                    self._game(), out, menu_ttf,
                    include_slot=self._font_deep,
                    progress=lambda c, t: self.prog(c, t))
                for p in r['txp_files']:
                    self.say('   %s: %d sheets' % (p['file'], p['sheets']))
                self.say('   %d sheets patched across %d packages'
                         % (r['txp_sheets'], len(r['txp_files'])))
                if r['slot_sheets']:
                    self.say('   SLOT.DAT: %d sheets, %d blocks rebuilt%s'
                             % (r['slot_sheets'], r['slot_blocks'],
                                (', %d overflowed' % len(r['slot_overflow']))
                                if r['slot_overflow'] else ''))
                if r['blocked_count']:
                    self.say('   %d sheets SKIPPED - they already store their own '
                             'glyphs at 0x90-0xBF, so one shared mapping cannot '
                             'reach them' % r['blocked_count'])
                m = r['mapping']
                self.say('   bytes: ' + ' '.join('%s=%s' % (c, m[c])
                                                 for c in list(m)[:8]) + ' ...')
            else:
                self.say('menu face not set - skipped')

            if sub_ttf and os.path.isfile(sub_ttf):
                self.say('subtitle face: %s' % os.path.basename(sub_ttf))
                s = pwfonts.install_subtitles(self._game(), out, sub_ttf,
                                              progress=lambda c, t: self.prog(c, t))
                for f in s['faces']:
                    if f.get('painted'):
                        self.say('   %s: %d glyphs into the free band at row %d'
                                 % (f['file'], f['painted'], f['band_row']))
                    else:
                        self.say('   %s: %s' % (f['file'], f.get('error', '?')))
                self.say('   subtitles use REAL Unicode - no byte smuggling there')
            else:
                self.say('subtitle face not set - skipped')
            self.say('->  %s' % out)
        self.run(job)

    def do_font_import(self):
        from tkinter import filedialog
        png = filedialog.askopenfilename(
            title='Edited atlas PNG (same size as the sheet)',
            initialdir=os.path.join(self.var_work.get(), 'fonts'),
            filetypes=[('PNG', '*.png'), ('All files', '*.*')])
        if not png:
            return

        def job():
            import pwfontatlas as FA
            import numpy as np
            from PIL import Image
            src = os.path.join(self._game(), 'Text', FA.FONT_TXP)
            atlas, _p, name = FA.open_txp(src)
            im = Image.open(png).convert('RGBA')
            if im.size != (atlas.w, atlas.h):
                raise RuntimeError('PNG is %dx%d, the sheet is %dx%d'
                                   % (im.size + (atlas.w, atlas.h)))
            new = np.array(im, dtype=np.uint8)
            old = atlas.image()
            changed = []
            for b in sorted(atlas.occupancy()):
                x, y = FA.cell_of(b)
                a = new[y:y + FA.CELL_H, x:x + FA.CELL_W]
                if not np.array_equal(a, old[y:y + FA.CELL_H, x:x + FA.CELL_W]):
                    atlas.put(b, a[..., 3])
                    changed.append(b)
            outp = os.path.join(self._work(), 'packed', 'Text', FA.FONT_TXP)
            FA.save_txp(atlas, outp, name)
            self.say('%d cells changed, %d blocks re-encoded'
                     % (len(changed), len(atlas.touched_blocks(changed))))
            self.say('->  %s' % outp)
        self.run(job)

    # -------------------------------------------------- story text (SLOT) --
    def _slot_pair(self):
        """The SLOT container, preferring MLG (all six languages)."""
        g = self._game()
        for sub in ('MLG', 'EXLANG'):
            d = os.path.join(g, sub, 'disc0_rel')
            dat, key = os.path.join(d, '002aba34.DAT'), os.path.join(d, '002aba34.KEY')
            if os.path.isfile(dat) and os.path.isfile(key):
                return dat, key, sub
        raise RuntimeError('002aba34.DAT / .KEY not found under %s' % g)

    def do_slot_unpack(self):
        def job():
            import slottext
            dat, key, sub = self._slot_pair()
            out = os.path.join(self._work(), 'text')
            os.makedirs(out, exist_ok=True)
            path = os.path.join(out, 'slot_story.txt')
            self.say('SLOT.DAT from %s - decompressing 2137 blocks...' % sub)
            r = slottext.export(dat, key, path, en_only=self._en_only,
                                progress=lambda c, t: self.prog(c, t))
            self.say('%d %s  ->  %s' % (r['strings'], self.t('strings'), path))
        self.run(job)

    def do_slot_pack(self):
        from tkinter import filedialog
        txt = filedialog.askopenfilename(
            title='Translated story text',
            initialdir=os.path.join(self.var_work.get(), 'text'),
            filetypes=[('Text', '*.txt'), ('All files', '*.*')])
        if not txt:
            return

        def job():
            import slottext
            dat, key, sub = self._slot_pair()
            out = os.path.join(self._work(), 'packed', sub, 'disc0_rel')
            self.say('applying translation to SLOT.DAT (%s)...' % sub)
            r = slottext.apply(dat, key, txt, out,
                               progress=lambda c, t: self.prog(c, t))
            if not r.get('blocks'):
                self.say(r.get('note', 'nothing changed'))
                return
            self.say('%d %s in %d blocks  ->  %s'
                     % (r['strings'], self.t('strings'), r['blocks'], out))
            if r.get('overflow'):
                self.say('%d block(s) too big to fit and were SKIPPED - '
                         'shorten the text in them:' % r['overflow'])
                for o in r['overflow_list'][:8]:
                    self.say('   page %s needs %d pages, has %d'
                             % (o['page'], o['need'], o['budget']))
            self.say('copy BOTH 002aba34.DAT and .KEY into the game folder')
        self.run(job)

    # -------------------------------------------------------------- text --
    def do_unpack_text(self):
        def job():
            import olang
            g, w = self._game(), self._work()
            olang.GAME = g
            olang.DIRS = [('MLG', os.path.join(g, 'MLG', 'Text')),
                          ('EXLANG', os.path.join(g, 'EXLANG', 'Text'))]
            out = os.path.join(w, 'text')
            os.makedirs(out, exist_ok=True)
            en_only = self._en_only
            files = list(olang._shipped())
            self.say('%d .olang%s' % (len(files),
                                      '  [en only]' if en_only else '  [all languages]'))
            blocks, n, skipped, empty = [], 0, 0, 0
            for k, (tag, fn, p) in enumerate(files):
                self.prog(k + 1, len(files))
                f = olang.read(p)
                langs = f.pool_langs()
                stem = os.path.splitext(fn)[0]
                took = 0
                for i, s in enumerate(f.pool):
                    if en_only and 'en' not in langs[i]:
                        skipped += 1
                        continue
                    if not s:
                        # Nothing to translate, and it is not noise worth
                        # showing: EXLANG is a Portuguese overlay whose English
                        # column points at exactly one entry - the empty string.
                        empty += 1
                        continue
                    n += 1
                    took += 1
                    key = 'OLANG/%s/%s/%04d/%s' % (tag, stem, i,
                                                   '+'.join(langs[i]) or '-')
                    one = olang.flat(s)
                    blocks.append('### %d  \u2014 %s \u00b7 %s\r\n%s\r\n\r\n'
                                  % (n, key, one, one))
                self.say('  %-8s %-20s %5d / %-5d %s'
                         % (tag, fn, took, len(f.pool), self.t('strings')))
            dst = os.path.join(out, 'olang_strings.en.txt' if en_only
                               else 'olang_strings.txt')
            head = olang.HEAD.replace('\n', '\r\n')
            if en_only:
                head = head.replace('every string in every .olang',
                                    'the ENGLISH strings only')
            with open(dst, 'w', encoding='utf-8', newline='') as fh:
                fh.write(head)
                fh.writelines(blocks)
            self.say('')
            if en_only:
                self.say(self.t('skipped_other') % skipped)
            if empty:
                self.say(self.t('skipped_empty') % empty)
            self.say('%d %s  ->  %s' % (n, self.t('strings'), dst))
        self.run(job)

    def do_pack_text(self):
        path = filedialog.askopenfilename(
            title=self.t('pick_txt'),
            initialdir=os.path.join(self.var_work.get(), 'text'),
            filetypes=[('Text', '*.txt'), ('All', '*.*')])
        if not path:
            return

        def job():
            import olang
            g, w = self._game(), self._work()
            olang.GAME = g
            olang.DIRS = [('MLG', os.path.join(g, 'MLG', 'Text')),
                          ('EXLANG', os.path.join(g, 'EXLANG', 'Text'))]
            out = os.path.join(w, 'packed')
            self.say('%s' % path)
            written, applied, warn = olang.apply_txt(
                path, out, encrypted=True,
                progress=lambda c, t, fn: (self.prog(c, t),
                                           self.say('  %s' % fn)))
            self.say('')
            self.say('%d %s, %d %s, %d %s'
                     % (written, self.t('files'), applied, self.t('strings'),
                        len(warn), self.t('warn')))
            for x in warn[:20]:
                self.say('  ! ' + x)
            self.say('->  %s' % out)
        self.run(job)

    # ---------------------------------------------------------- textures --
    def do_txp(self):
        def job():
            import txp_unpack
            g, w = self._game(), self._work()
            out = os.path.join(w, 'textures')
            todo = []
            for sub in ('Text', 'loading'):
                d = os.path.join(g, sub)
                if os.path.isdir(d):
                    todo += [os.path.join(d, n) for n in sorted(os.listdir(d))
                             if n.lower().endswith('.txp')]
            self.say('%d .txp' % len(todo))
            for k, p in enumerate(todo):
                self.prog(k + 1, len(todo))
                rows = txp_unpack.unpack(p, out)
                fonts = sum(1 for r in rows if r[6])
                self.say('  %-14s %3d textures, %2d font-like'
                         % (os.path.basename(p), len(rows), fonts))
            self.say('')
            self.say('->  %s' % out)
        self.run(job)

    def do_pack_txp(self):
        def job():
            import txp_pack
            g, w = self._game(), self._work()
            src = os.path.join(w, 'textures')
            if not os.path.isdir(src):
                raise RuntimeError(self._no_file_msg % src)
            out = os.path.join(w, 'packed')
            subs = [d for d in sorted(os.listdir(src))
                    if os.path.isdir(os.path.join(src, d))]
            self.say('%d %s' % (len(subs), self.t('files')))
            total = 0
            for k, stem in enumerate(subs):
                self.prog(k + 1, len(subs))
                orig = None
                for sub in ('Text', 'loading'):
                    p = os.path.join(g, sub, stem + '.txp')
                    if os.path.isfile(p):
                        orig = p
                        break
                if not orig:
                    self.say('  %-14s (no matching .txp in the game)' % stem)
                    continue
                path, n, warn = txp_pack.pack(
                    orig, os.path.join(src, stem),
                    os.path.join(out, stem + '.txp'))
                total += n
                self.say('  %-14s %d' % (stem, n))
                for x in warn[:5]:
                    self.say('     ! ' + x)
            self.say('')
            self.say('%d  ->  %s' % (total, out))
        self.run(job)

    def do_all_pdt(self):
        def job():
            import pdt_unpack
            g, w = self._game(), self._work()
            out = os.path.join(w, 'pdt')
            todo = []
            for sub in ('MLG/disc0_rel', 'EXLANG/disc0_rel'):
                d = os.path.join(g, *sub.split('/'))
                if not os.path.isdir(d):
                    continue
                for n in sorted(os.listdir(d)):
                    if n.lower().endswith('.pdt'):
                        todo.append(os.path.join(d, n))
                if todo:
                    break        # both folders carry the same archives
            if not todo:
                raise RuntimeError(self._no_file_msg % '*.PDT')
            self.say('%d .PDT' % len(todo))
            self.q.put(('spin', True))
            try:
                for p in todo:
                    self.say('  %s' % os.path.basename(p))
                    # only STAGEDAT is worth digging into; the rest are audio
                    deep = os.path.basename(p).lower().startswith('009645fa')
                    pdt_unpack.unpack(p, out, deep=deep)
            finally:
                self.q.put(('spin', False))
            self.say('')
            self.say('->  %s' % out)
        self.run(job)

    def do_crypt(self, decrypt):
        path = filedialog.askopenfilename(title=self.t('pick_any'),
                                          initialdir=self.var_game.get() or None)
        if not path:
            return

        def job():
            import pwcrypt
            w = self._work()
            out = os.path.join(w, 'crypt')
            os.makedirs(out, exist_ok=True)
            name = os.path.basename(path)
            # The cipher is keyed by the name, and it is its own inverse, so the
            # only thing that differs between the two directions is which name
            # the key is taken from - the source when unwrapping, the
            # destination when putting a file back.
            if decrypt:
                dst = os.path.join(out, name + '.bin')
                key = name                     # unwrapping: key from the source
            else:
                # putting a file back: strip the .bin we added, and key off the
                # name the game will see
                key = name[:-4] if name.lower().endswith('.bin') else name
                dst = os.path.join(out, key)
            data = open(path, 'rb').read()
            open(dst, 'wb').write(pwcrypt.decrypt(data, key))
            self.say('%s  (%d bytes, key = %s)' % (name, len(data), key))
            self.say('->  %s' % dst)
        self.run(job)

    def do_verify(self):
        def job():
            import pwcrypt
            g = self._game()
            exts = ('.olang', '.txp', '.xpr')
            files = []
            for root, _, fs in os.walk(g):
                for fn in fs:
                    if fn.lower().endswith(exts):
                        files.append(os.path.join(root, fn))
            files.sort()
            self.say('%d %s' % (len(files), self.t('files')))
            good = bad = 0
            total = 0
            for k, p in enumerate(files):
                self.prog(k + 1, len(files))
                raw = open(p, 'rb').read()
                total += len(raw)
                name = os.path.basename(p)
                back = pwcrypt.decrypt(pwcrypt.decrypt(raw, name), name)
                if back == raw:
                    good += 1
                else:
                    bad += 1
                    self.say('  !! %s' % os.path.relpath(p, g))
            self.say('')
            self.say('%d ok, %d bad, %.1f MB' % (good, bad, total / 1e6))
        self.run(job)

    def do_xpr(self):
        def job():
            import pwfont_unpack
            g, w = self._game(), self._work()
            fd = os.path.join(g, 'FONT')
            if not os.path.isdir(fd):
                raise RuntimeError(self._no_game_msg % fd)
            out = os.path.join(w, 'fonts')
            srcs = [os.path.join(fd, n) for n in sorted(os.listdir(fd))
                    if n.lower().endswith('.xpr')]
            for k, s in enumerate(srcs):
                self.prog(k + 1, len(srcs))
                f, cov = pwfont_unpack.unpack(s, out)
                self.say('  %-14s atlas %dx%d, %d glyphs, %d codes'
                         % (os.path.basename(s), f.width, f.height,
                            f.n_glyphs, len(cov)))
            self.say('')
            self.say('->  %s' % out)
        self.run(job)

    def do_pdt(self):
        def job():
            import pdt_unpack
            g, w = self._game(), self._work()
            out = os.path.join(w, 'pdt')
            found = None
            for sub in ('MLG/disc0_rel', 'EXLANG/disc0_rel'):
                d = os.path.join(g, *sub.split('/'))
                p = os.path.join(d, '009645fa.PDT')
                if os.path.isfile(p):
                    found = p
                    break
            if not found:
                raise RuntimeError(self._no_file_msg % '009645fa.PDT (STAGEDAT)')
            self.say('STAGEDAT.PDT  %s' % found)
            self.say(self._busy_msg)
            self.q.put(('spin', True))
            try:
                pdt_unpack.unpack(found, out)
            finally:
                self.q.put(('spin', False))
            self.say('->  %s' % out)
        self.run(job)


if __name__ == '__main__':
    Studio().mainloop()
