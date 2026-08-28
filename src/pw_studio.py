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
VERSION = '1.0'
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
        self.title('%s %s' % (APP, VERSION))
        self.geometry('880x620')
        self.minsize(760, 520)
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
        self.tab_tex.columnconfigure(1, weight=1)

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
        self.nb.tab(1, text=self.t('tab_tex'))
        self.b_unpack_text.config(text=self.t('unpack_text'))
        self.h_unpack_text.config(text=self.t('unpack_text_hint'))
        self.c_en_only.config(text=self.t('en_only'))
        self.b_pack_text.config(text=self.t('pack_text'))
        self.h_pack_text.config(text=self.t('pack_text_hint'))
        self.b_txp.config(text=self.t('unpack_txp'))
        self.b_xpr.config(text=self.t('unpack_xpr'))
        self.b_pdt.config(text=self.t('unpack_pdt'))
        self.h_tex.config(text=self.t('tex_hint'))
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
                elif kind == 'status':
                    self.status.config(text=payload)
                elif kind == 'done':
                    self.busy = False
                    for b in (self.b_unpack_text, self.b_pack_text,
                              self.b_txp, self.b_xpr, self.b_pdt):
                        b.state(['!disabled'])
        except queue.Empty:
            pass
        self.after(80, self._pump)

    def run(self, fn):
        if self.busy:
            return
        self.busy = True
        for b in (self.b_unpack_text, self.b_pack_text,
                  self.b_txp, self.b_xpr, self.b_pdt):
            b.state(['disabled'])
        self.q.put(('status', self.t('busy')))

        def wrap():
            try:
                fn()
                self.q.put(('status', self.t('done')))
            except Exception as e:
                self.say('')
                self.say('%s: %s' % (self.t('failed'), e))
                for line in traceback.format_exc().splitlines():
                    self.say('    ' + line)
                self.q.put(('status', self.t('failed')))
            finally:
                self.q.put(('done', None))

        threading.Thread(target=wrap, daemon=True).start()

    def _game(self):
        g = self.var_game.get()
        if not os.path.isdir(g):
            raise RuntimeError(self.t('no_game') % g)
        return g

    def _work(self):
        w = self.var_work.get()
        os.makedirs(w, exist_ok=True)
        return w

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
            en_only = bool(self.var_en_only.get())
            files = list(olang._shipped())
            self.say('%d .olang%s' % (len(files),
                                      '  [en only]' if en_only else '  [all languages]'))
            blocks, n, skipped = [], 0, 0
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

    def do_xpr(self):
        def job():
            import pwfont_unpack
            g, w = self._game(), self._work()
            fd = os.path.join(g, 'FONT')
            if not os.path.isdir(fd):
                raise RuntimeError(self.t('no_game') % fd)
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
                raise RuntimeError(self.t('no_file') % '009645fa.PDT (STAGEDAT)')
            self.say('STAGEDAT.PDT  %s' % found)
            self.say(self.t('busy'))
            self.pb.configure(mode='indeterminate')
            pdt_unpack.unpack(found, out)
            self.pb.configure(mode='determinate')
            self.say('->  %s' % out)
        self.run(job)


if __name__ == '__main__':
    Studio().mainloop()
