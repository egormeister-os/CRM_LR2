import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date
from decimal import Decimal
from services import STAGES, ROLES

FONT = 'Segoe UI'

BLUE = '#0078d7'
BLUE_DARK = '#005a9e'
GREEN = '#107c41'
ORANGE = '#d73b02'
RED = '#e81123'
GRAY_BTN = '#e1e1e1'
BG = '#ffffff'
BAR_BG = '#fafafa'
SIDEBAR_BG = '#fafafa'
STATUS_BG = '#f0f0f0'
BORDER = '#e1dfdd'
TEXT = '#333333'
MUTED = '#666666'
ACTIVE_BG = '#e6f2ff'
PH_FG = '#9a9a9a'
COLUMN_BG = '#f5f5f5'
COLUMN_SEP = '#d0d0d0'

STAGE_COLORS = ['#0078d7', '#d73b02', '#b4009f', '#107c42']
CHIP_DONE = '#107c42'
CHIP_CURRENT = '#0078d7'
CHIP_FUTURE = '#cccccc'
CHIP_REJECT = '#e81123'

STATUS_STAGE = {'Контакт': 'Первичный контакт', 'КП / Договор': 'КП/Договор'}

PLAN_EMPLOYEE = Decimal('150000')
PLAN_DEALS = 20
MONTHS = ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня',
          'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря']
MONTHS_SHORT = ['янв.', 'февр.', 'мар.', 'апр.', 'мая', 'июн.',
                'июл.', 'авг.', 'сен.', 'окт.', 'нояб.', 'дек.']
MONTHS_NOM = ['Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь',
              'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь']


def money(value):
    d = Decimal(str(value))
    s = f'{d:,.2f}'.rstrip('0').rstrip('.')
    return s.replace(',', ' ')


def short_date(iso):
    try:
        p = str(iso).split('-')
        return f'{p[2]}.{p[1]}'
    except Exception:
        return str(iso)


def full_date(iso):
    try:
        p = str(iso).split('-')
        return f'{p[2]}.{p[1]}.{p[0]}'
    except Exception:
        return str(iso)


def stamp(value):
    text = str(value)
    try:
        date_part, time_part = text.split(' ', 1)
        return f'{full_date(date_part)} {time_part}'
    except Exception:
        return full_date(text)


def ru_month(key):
    try:
        y, m = key.split('-')
        return f'{MONTHS[int(m) - 1]} {y}'
    except Exception:
        return key


STYLED = False


def apply_styles(widget):
    global STYLED
    if STYLED:
        return
    STYLED = True
    s = ttk.Style(widget)
    try:
        s.theme_use('clam')
    except Exception:
        pass
    s.configure('TFrame', background=BG)
    s.configure('TLabel', background=BG, foreground=TEXT)
    s.configure('TButton', background=GRAY_BTN, foreground=TEXT, borderwidth=1,
                focusthickness=1, focuscolor=BG, padding=(12, 6), font=(FONT, 10))
    s.map('TButton', background=[('active', '#d0d0d0')])
    s.configure('TCheckbutton', background=BG, foreground=TEXT, font=(FONT, 10))
    s.configure('TEntry', fieldbackground='white', foreground=TEXT, insertcolor=TEXT,
                bordercolor=BORDER, lightcolor='white', darkcolor='white', padding=5,
                font=(FONT, 10))
    s.configure('TCombobox', fieldbackground='white', foreground=TEXT, background='white',
                arrowcolor=TEXT, bordercolor=BORDER, padding=5, font=(FONT, 10))
    s.map('TCombobox', fieldbackground=[('readonly', 'white')],
          foreground=[('readonly', TEXT)],
          selectbackground=[('readonly', 'white')],
          selectforeground=[('readonly', TEXT)])
    s.configure('TLabelframe', background=BG, foreground=TEXT, bordercolor=BORDER,
                borderwidth=1, padding=10)
    s.configure('TLabelframe.Label', background=BG, foreground=BLUE_DARK,
                font=(FONT, 10, 'bold'))
    s.configure('Treeview', background='white', foreground=TEXT, fieldbackground='white',
                bordercolor=BORDER, font=(FONT, 9), rowheight=22)
    s.configure('Treeview.Heading', background='#f0f0f0', foreground=TEXT,
                font=(FONT, 9, 'bold'))
    s.map('Treeview', background=[('selected', ACTIVE_BG)],
          foreground=[('selected', TEXT)])
    s.configure('Vertical.TScrollbar', background=GRAY_BTN, troughcolor='#f5f5f5',
                bordercolor=BORDER, arrowcolor=TEXT)
    s.configure('Horizontal.TScrollbar', background=GRAY_BTN, troughcolor='#f5f5f5',
                bordercolor=BORDER, arrowcolor=TEXT)


class Button(tk.Label):
    _PALETTE = {
        'primary': (BLUE, '#ffffff', BLUE_DARK),
        'success': (GREEN, '#ffffff', '#0b5c30'),
        'warning': (ORANGE, '#ffffff', '#b23002'),
        'secondary': (GRAY_BTN, TEXT, '#d0d0d0'),
        'flat': (BG, BLUE, ACTIVE_BG),
        'plain': (BG, TEXT, '#f0f0f0'),
        'outline': (BG, BLUE, ACTIVE_BG),
        'outline_red': (BG, ORANGE, '#fde7e0'),
        'outline_gray': (BG, TEXT, '#f0f0f0'),
        'link': (BG, BLUE, ACTIVE_BG),
    }

    def __init__(self, master, text, command=None, kind='secondary', **kw):
        bg, fg, active = self._PALETTE.get(kind, self._PALETTE['secondary'])
        if kind in ('outline', 'outline_red', 'outline_gray'):
            edge = {'outline': BLUE, 'outline_red': ORANGE,
                    'outline_gray': '#8a8a8a'}[kind]
            kw.setdefault('highlightthickness', 1)
            kw.setdefault('highlightbackground', edge)
            kw.setdefault('highlightcolor', edge)
        super().__init__(master, text=text, bg=bg, fg=fg,
                         activebackground=active, activeforeground=fg,
                         padx=16, pady=7, cursor='hand2',
                         font=(FONT, 10, 'bold' if kind in
                               ('primary', 'success', 'warning', 'outline',
                                'outline_red', 'link') else 'normal'), **kw)
        self._command = command
        self.bind('<Button-1>', self._on_click)

    def _on_click(self, event=None):
        if self._command is not None:
            self._command()


class PlaceholderEntry(ttk.Entry):
    def __init__(self, master, placeholder='', textvariable=None, **kw):
        self.placeholder = placeholder
        self.var = textvariable or tk.StringVar()
        super().__init__(master, textvariable=self.var, **kw)
        self._is_placeholder = True
        self.var.set(placeholder)
        self.configure(foreground=PH_FG)
        self.bind('<FocusIn>', self._on_focus_in)
        self.bind('<FocusOut>', self._on_focus_out)

    def _on_focus_in(self, event):
        if self._is_placeholder:
            self.var.set('')
            self.configure(foreground=TEXT)
            self._is_placeholder = False

    def _on_focus_out(self, event):
        if not self.var.get().strip():
            self.var.set(self.placeholder)
            self.configure(foreground=PH_FG)
            self._is_placeholder = True

    def value(self):
        return '' if self._is_placeholder else self.var.get().strip()


class Window:
    def __init__(self, app, title, size='700x430', root=False, chrome=True):
        self.app = app
        self.w = app.root if root else tk.Toplevel(app.root)
        self.w.title(title)
        self.w.geometry(size)
        self.size = size
        self.w.configure(bg=BG)
        apply_styles(self.w)
        self.body = None
        if chrome:
            self.body = tk.Frame(self.w, bg=BG, padx=14, pady=14)
            self.body.pack(fill='both', expand=True)

    def button(self, parent, text, command, kind='secondary', **kw):
        return Button(parent, text=text, command=lambda: self.safe(command),
                      kind=kind, **kw)

    def safe(self, fn):
        try:
            return fn()
        except Exception as e:
            messagebox.showerror('Ошибка', str(e), parent=self.w)

    def fields(self, items, parent=None):
        form = tk.Frame(parent or self.body, bg=BG)
        form.pack(fill='x')
        form.columnconfigure(0, weight=1)
        result = {}
        for i, (name, default, options, secret) in enumerate(items):
            tk.Label(form, text=name, bg=BG, fg=TEXT, font=(FONT, 10), anchor='w').grid(
                row=i * 2, column=0, sticky='ew', pady=(10, 3))
            var = tk.StringVar(value=default)
            result[name] = var
            if options:
                widget = ttk.Combobox(form, textvariable=var, values=list(options), state='readonly')
            else:
                widget = ttk.Entry(form, textvariable=var, show='*' if secret else '')
            widget.grid(row=i * 2 + 1, column=0, sticky='ew')
        return result

    def buttons(self, items, align='left'):
        row = tk.Frame(self.body, bg=BG)
        row.pack(fill='x', pady=(18, 0))
        if align in ('center', 'right'):
            holder = tk.Frame(row, bg=BG)
            holder.pack(anchor='center' if align == 'center' else 'e')
            parent = holder
        else:
            parent = row
        for text, command, kind in items:
            self.button(parent, text, command, kind).pack(side='left', padx=(0, 10))
        return row

    def statusbar(self, parent, text):
        if getattr(self, '_status_bar', None) is not None:
            self._status_bar.destroy()
        if self.body is not None:
            self.body.pack_forget()
        bar = tk.Frame(parent, bg=STATUS_BG, height=28)
        bar.pack(fill='x', side='bottom')
        bar.pack_propagate(False)
        label = tk.Label(bar, text=text, bg=STATUS_BG, fg=TEXT, font=(FONT, 9),
                         anchor='w', padx=10)
        label.pack(fill='both', expand=True)
        self._status_bar = bar
        self._status_label = label
        if self.body is not None:
            self.body.pack(fill='both', expand=True, side='top')
        return label

    def close(self):
        self.w.destroy()


class ОкноАвторизации(Window):
    def __init__(self, app):
        super().__init__(app, 'Авторизация — CRM «Клиентская база»', '480x340', True)
        tk.Label(self.body, text='Вход в корпоративную систему', bg=BG, fg=BLUE_DARK,
                 font=(FONT, 15, 'bold'), justify='center').pack(fill='x', pady=(0, 14))
        self.f = self.fields([
            ('Логин / Email:', '', None, False),
            ('Пароль:', '', None, True),
        ])
        self.remember = tk.BooleanVar(value=True)
        tk.Checkbutton(self.body, text='Запомнить учетные данные', variable=self.remember,
                       bg=BG, fg=TEXT, activebackground=BG, font=(FONT, 10),
                       anchor='w').pack(fill='x', pady=(12, 0))
        row = tk.Frame(self.body, bg=BG)
        row.pack(fill='x', pady=(18, 0))
        self.button(row, 'Вход', self.войти, 'primary').pack(side='left', padx=(0, 10))
        self.button(row, 'Регистрация', self.registration, 'outline').pack(
            side='left', padx=(0, 10))
        self.button(row, 'Отмена', self.close, 'secondary').pack(side='left')
        self.w.bind('<Return>', lambda e: self.safe(self.войти))
        self.f['Логин / Email:'].set(app.last_login)

    def войти(self):
        login, pw = self.values()
        self.app.auth.войти(login, pw)
        self.app.last_login = login if self.remember.get() else ''
        self.app.show_main()

    def registration(self):
        self.app.create(ОкноРегистрации)

    def values(self):
        return [v.get().strip() for v in self.f.values()]


class ОкноРегистрации(Window):
    def __init__(self, app):
        super().__init__(app, 'Регистрация — CRM «Клиентская база»', '520x560')
        box = ttk.LabelFrame(self.body, text='Регистрация сотрудника', padding=12)
        box.pack(fill='both', expand=True)
        self.f = self.fields([
            ('ФИО сотрудника:', '', None, False),
            ('Корпоративный Email (логин):', '', None, False),
            ('Должность / Роль:', ROLES[0], ROLES, False),
            ('Пароль (не менее 8 символов):', '', None, True),
            ('Повторите пароль:', '', None, True),
        ], parent=box)
        self.agree = tk.BooleanVar(value=True)
        tk.Checkbutton(box, text='Согласен с политикой безопасности', variable=self.agree,
                       bg=BG, fg=TEXT, activebackground=BG, font=(FONT, 10),
                       anchor='w').pack(fill='x', pady=(12, 0))
        self.buttons([
            ('Зарегистрироваться', self.save, 'primary'),
            ('Назад', self.close, 'secondary'),
        ], align='right')

    def save(self):
        name, login, role, password, repeat = self.values()
        if password != repeat:
            raise ValueError('Пароли не совпадают.')
        if not self.agree.get():
            raise ValueError('Подтвердите согласие с политикой безопасности.')
        self.app.auth.зарегистрировать(name, login, password, role)
        messagebox.showinfo('CRM', 'Сотрудник зарегистрирован', parent=self.w)
        if self.app.auth.user is None:
            self.app.auth.войти(login, password)
            self.app.show_main()
        else:
            self.close()

    def values(self):
        return [v.get().strip() for v in self.f.values()]


class ГлавноеОкно(Window):
    SECTIONS = ('Все сделки', 'Мои сделки')

    def __init__(self, app):
        role = app.auth.user.роль
        super().__init__(app, f'CRM «Клиентская база» v1.0 — [Рабочий стол: {role}]',
                         '1200x730', True, chrome=False)
        self.user = app.auth.user
        self.section = 'Все сделки'
        self.query = tk.StringVar()
        self.search = None
        self._build_chrome()
        self.refresh()

    def _build_chrome(self):
        w = self.w
        status = tk.Frame(w, bg=STATUS_BG, height=30)
        status.pack(fill='x', side='bottom')
        status.pack_propagate(False)
        self.status_label = tk.Label(status, bg=STATUS_BG, fg=TEXT, font=(FONT, 9),
                                     anchor='w', padx=10)
        self.status_label.pack(fill='both', expand=True)

        bar = tk.Frame(w, bg=BG, height=54)
        bar.pack(fill='x', side='top')
        bar.pack_propagate(False)
        tk.Frame(w, bg=COLUMN_SEP, height=1).pack(fill='x', side='top')
        left = tk.Frame(bar, bg=BG)
        left.pack(side='left', fill='y', padx=10, pady=9)
        right = tk.Frame(bar, bg=BG)
        right.pack(side='right', fill='y', padx=10, pady=9)

        if self.user.роль == ROLES[0]:
            self.button(left, '+ Новая сделка', lambda: self.app.create(ОкноНовойСделки),
                        'outline').pack(side='left', padx=(0, 8))
        if self.user.роль in (ROLES[0], ROLES[1]):
            self.button(left, '+ Контрагент', lambda: self.app.create(ОкноКарточкиКлиента),
                        'outline_gray').pack(side='left', padx=(0, 8))
        if self.user.роль == ROLES[2]:
            self.button(left, 'Регистрация сотрудника',
                        lambda: self.app.create(ОкноРегистрации),
                        'outline_gray').pack(side='left', padx=(0, 8))
        self.button(left, '🔄 Обновить', self.refresh, 'outline_gray').pack(
            side='left', padx=(0, 10))
        self.search = PlaceholderEntry(left, placeholder='🔍 Поиск сделок по воронке...',
                                       textvariable=self.query, width=26)
        self.search.pack(side='left')
        self.search.bind('<Return>', lambda e: self.safe(self.refresh))

        tk.Label(right, text=f'👤 {self.user.фио}', bg=BG, fg=TEXT,
                 font=(FONT, 10)).pack(side='left', padx=(0, 12))
        self.button(right, 'Выход', self.app.logout, 'outline_red').pack(side='left')

        main = tk.Frame(w, bg=BG)
        main.pack(fill='both', expand=True)
        self.sidebar = tk.Frame(main, bg=BG, width=280)
        self.sidebar.pack(side='left', fill='y')
        self.sidebar.pack_propagate(False)
        tk.Frame(main, width=1, bg=COLUMN_SEP).pack(side='left', fill='y')
        self.content = tk.Frame(main, bg=BG)
        self.content.pack(side='left', fill='both', expand=True)

    def refresh(self):
        self._render_sidebar()
        for child in self.content.winfo_children():
            child.destroy()
        deals = self._filtered()
        if self.section == 'Мои сделки':
            self._render_table(deals)
        else:
            self._render_kanban(deals)
        self.status_label.configure(text=(
            f'Готово | БД: SQLite (crm_local.db) | Пользователь: {self.user.фио} '
            f'[{self._short_role()}] | Сервер: онлайн'))

    def _short_role(self):
        return {ROLES[0]: 'Менеджер', ROLES[1]: 'Руководитель', ROLES[2]: 'Администратор'}[self.user.роль]

    def _query(self):
        return self.search.value().lower() if self.search else ''

    def _filtered(self):
        deals = self.app.deals.все()
        if self.section == 'Мои сделки':
            deals = [d for d in deals if d.менеджер == self.user.id]
        q = self._query()
        if q:
            deals = [d for d in deals if q in (d.названиеСделки + ' ' +
                                                self.app.clients.найтиПоId(d.клиент).названиеКомпании +
                                                ' ' + str(d.id)).lower()]
        return deals

    def _render_sidebar(self):
        for child in self.sidebar.winfo_children():
            child.destroy()
        deals = self.app.deals.все()
        all_count = len(deals)
        mine_count = sum(1 for d in deals if d.менеджер == self.user.id)

        tk.Label(self.sidebar, text='НАВИГАЦИЯ', bg='#ececec', fg=MUTED,
                 font=(FONT, 10, 'bold'), anchor='w', padx=16, pady=7).pack(fill='x')
        tk.Label(self.sidebar, text='▼ Воронка продаж', bg=BG, fg=BLUE_DARK,
                 font=(FONT, 13, 'bold'), anchor='w', padx=16, pady=8).pack(
            fill='x', pady=(10, 2))
        self._nav_item(f'• Все сделки ({all_count})', 'Все сделки', 30)
        self._nav_item(f'• Мои сделки ({mine_count})', 'Мои сделки', 30)
        self._separator()
        Button(self.sidebar, text='📊 Аналитика и отчеты',
               command=lambda: self.safe(
                   lambda: self.нажатьПерейтиВРаздел('Аналитика и отчеты')),
               kind='outline').pack(fill='x', padx=16, pady=4)
        self._separator()

        box = tk.Frame(self.sidebar, bg=BG, highlightbackground=BORDER,
                       highlightthickness=1)
        box.pack(fill='x', padx=16, pady=(4, 12))
        tk.Label(box, text='СВОДКА (ТЕКУЩАЯ):', bg=BG, fg=TEXT,
                 font=(FONT, 10, 'bold'), anchor='w', padx=12).pack(
            fill='x', pady=(10, 4))
        clients = len(self.app.clients.все())
        open_tasks = sum(t.статус == 'Открыта' for d in deals
                         for t in self.app.tasks.получитьПоСделке(d.id))
        month = date.today().strftime('%Y-%m')
        revenue = sum((d.сумма for d in deals
                       if d.текущийЭтап == 'Победа' and d.датаСоздания.startswith(month)),
                      Decimal(0))
        for text, color in ((f'Всего контрагентов: {clients}', TEXT),
                            (f'Активных задач: {open_tasks}', TEXT),
                            (f'Выручка мес.: {money(revenue)} руб.', GREEN)):
            tk.Label(box, text=text, bg=BG, fg=color, font=(FONT, 10),
                     anchor='w', padx=12, pady=3).pack(fill='x')
        tk.Frame(box, height=12, bg=BG).pack()

    def _nav_item(self, text, key, indent=0):
        active = self.section == key
        item = tk.Label(self.sidebar, text=text, bg=ACTIVE_BG if active else BG,
                        fg=BLUE_DARK if active else TEXT,
                        font=(FONT, 11, 'bold' if active else 'normal'),
                        anchor='w', padx=16 + indent, pady=7, cursor='hand2')
        item.pack(fill='x')
        item.bind('<Button-1>', lambda e, k=key: self.safe(lambda: self.нажатьПерейтиВРаздел(k)))
        item.bind('<Enter>', lambda e, a=active: item.configure(
            bg='#d9ecff' if a else '#f2f2f2'))
        item.bind('<Leave>', lambda e, a=active: item.configure(
            bg=ACTIVE_BG if a else BG))

    def _separator(self):
        tk.Frame(self.sidebar, height=1, bg=COLUMN_SEP).pack(fill='x', padx=16, pady=8)

    def нажатьПерейтиВРаздел(self, раздел):
        if раздел == 'Аналитика и отчеты':
            self.app.create(ОкноОтчетовИАналитики)
            return
        self.section = раздел
        self.refresh()

    def _render_kanban(self, deals):
        board = tk.Frame(self.content, bg=BG)
        board.pack(fill='both', expand=True, padx=8, pady=8)
        for i, stage in enumerate(STAGES[:4]):
            board.columnconfigure(i, weight=1, uniform='stage')
            board.rowconfigure(0, weight=1)
            column = tk.Frame(board, bg=COLUMN_BG, highlightbackground=COLUMN_SEP,
                              highlightthickness=1)
            column.grid(row=0, column=i, sticky='nsew', padx=4)
            items = [d for d in deals if d.текущийЭтап == stage]
            tk.Label(column, text=f'{i + 1}. {stage} ({len(items)})', bg=STAGE_COLORS[i],
                     fg='white', font=(FONT, 12, 'bold'), pady=9).pack(fill='x')
            canvas = tk.Canvas(column, bg=COLUMN_BG, highlightthickness=0, width=200)
            canvas.pack(side='left', fill='both', expand=True)
            scroll = ttk.Scrollbar(column, orient='vertical', command=canvas.yview)
            canvas.configure(yscrollcommand=scroll.set)
            inner = tk.Frame(canvas, bg=COLUMN_BG)
            ident = canvas.create_window((0, 0), window=inner, anchor='nw')
            inner.bind('<Configure>', lambda e, c=canvas: c.configure(scrollregion=c.bbox('all')))
            canvas.bind('<Configure>', lambda e, c=canvas, i=ident: c.itemconfigure(i, width=e.width))
            for deal in items:
                self._card(inner, deal)
            canvas.bind('<Configure>',
                        lambda e, c=canvas, s=scroll: c.after_idle(
                            lambda: self._fit_scroll(c, s)), add='+')

    @staticmethod
    def _fit_scroll(canvas, scroll):
        try:
            box = canvas.bbox('all')
            need = bool(box) and box[3] > canvas.winfo_height() + 2
        except Exception:
            need = False
        if need and not scroll.winfo_ismapped():
            scroll.pack(side='right', fill='y')
        elif not need and scroll.winfo_ismapped():
            scroll.pack_forget()

    @staticmethod
    def _stage_color(stage):
        if stage == 'Отказ':
            return CHIP_REJECT
        if stage in STAGES[:4]:
            return STAGE_COLORS[STAGES.index(stage)]
        return BLUE

    def _card(self, parent, deal):
        client = self.app.clients.найтиПоId(deal.клиент)
        manager = next((u for u in self.app.users.все() if u.id == deal.менеджер), None)
        tasks = self.app.tasks.получитьПоСделке(deal.id)
        open_task = next((t for t in tasks if t.статус == 'Открыта'), None)
        color = self._stage_color(deal.текущийЭтап)
        card = tk.Frame(parent, bg='white', highlightbackground=BORDER, highlightthickness=1)
        card.pack(fill='x', padx=8, pady=7)
        tk.Label(card, text=client.названиеКомпании, bg='white', fg=TEXT,
                 font=(FONT, 11, 'bold'), anchor='w', justify='left', wraplength=180,
                 padx=10).pack(fill='x', pady=(9, 3))
        tk.Label(card, text=f'{money(deal.сумма)} руб.', bg='white', fg=color,
                 font=(FONT, 12, 'bold'), anchor='w', padx=10).pack(fill='x')
        line = tk.Frame(card, bg='white')
        line.pack(fill='x', padx=10, pady=(4, 0))
        tk.Label(line, text='Сделка ', bg='white', fg=MUTED, font=(FONT, 9)).pack(side='left')
        tk.Label(line, text=f'№{deal.id}', bg='white', fg=BLUE, font=(FONT, 9)).pack(side='left')
        tk.Label(line, text=f' | {manager.фио if manager else "—"}', bg='white',
                 fg=MUTED, font=(FONT, 9)).pack(side='left')
        if deal.текущийЭтап == 'Победа':
            tk.Label(card, text='✓ Оплачено 100%', bg='white', fg=GREEN,
                     font=(FONT, 9), anchor='w', padx=10).pack(fill='x', pady=(4, 0))
        elif open_task:
            tk.Label(card, text=f'⏰ Срок: {short_date(open_task.срок)}', bg='white',
                     fg=ORANGE, font=(FONT, 9), anchor='w', padx=10).pack(
                     fill='x', pady=(4, 0))
        self.button(card, '[Открыть карточку]',
                    lambda: self.app.create(ОкноОткрытияКарточки, deal.id),
                    'link', anchor='w').pack(fill='x', padx=10, pady=(9, 10))

    def _render_table(self, deals):
        wrap = tk.Frame(self.content, bg=BG)
        wrap.pack(fill='both', expand=True, padx=10, pady=10)
        title = self.section
        tk.Label(wrap, text=title, bg=BG, fg=BLUE_DARK, font=(FONT, 13, 'bold'),
                 anchor='w').pack(fill='x', pady=(0, 8))
        table = ttk.Treeview(wrap, columns=('id', 'title', 'client', 'stage', 'amount', 'manager'),
                             show='headings')
        table.pack(fill='both', expand=True)
        for col, label, width in (('id', '№', 50), ('title', 'Название сделки', 220),
                                  ('client', 'Контрагент', 170), ('stage', 'Этап', 130),
                                  ('amount', 'Сумма', 110), ('manager', 'Ответственный', 150)):
            table.heading(col, text=label)
            table.column(col, width=width, anchor='w')
        users = {u.id: u.фио for u in self.app.users.все()}
        for deal in deals:
            client = self.app.clients.найтиПоId(deal.клиент)
            table.insert('', 'end', iid=str(deal.id),
                         values=(deal.id, deal.названиеСделки, client.названиеКомпании,
                                 deal.текущийЭтап, money(deal.сумма),
                                 users.get(deal.менеджер, '—')))
        row = tk.Frame(wrap, bg=BG)
        row.pack(fill='x', pady=(10, 0))
        self.button(row, 'Открыть карточку', self._open_selected, 'primary').pack(side='left')
        table.bind('<Double-1>', lambda e: self.safe(self._open_selected))
        self._table = table

    def _open_selected(self):
        selection = self._table.selection()
        if not selection:
            raise ValueError('Выберите сделку в списке.')
        self.app.create(ОкноОткрытияКарточки, int(selection[0]))

    def нажатьНоваяСделка(self):
        self.app.create(ОкноНовойСделки)

    def нажатьАналитикаИОтчеты(self):
        self.app.create(ОкноОтчетовИАналитики)


class ОкноОткрытияКарточки(Window):
    def __init__(self, app, id):
        deal = app.deal_service.получитьСделку(id)
        client = app.client_service.получитьКлиента(deal)
        super().__init__(app, f'Открыть карточку — {client.названиеКомпании} (Сделка №{id})',
                         '640x470')
        top = tk.Frame(self.body, bg=BG)
        top.pack(fill='x')
        tk.Label(top, text=client.названиеКомпании, bg=BG, fg=TEXT,
                 font=(FONT, 15, 'bold'), anchor='w').pack(side='left')
        stage = deal.текущийЭтап
        badge = stage if stage not in STAGES[:4] else f'{STAGES.index(stage) + 1}. {stage}'
        if stage == 'Отказ':
            badge = f'Отказ (этап {self._reject_stage(app, id)})'
        tk.Label(top, text=f'Этап: {badge}', bg=BLUE, fg='white',
                 font=(FONT, 10, 'bold'), padx=12, pady=5).pack(side='right')

        manager = next((u for u in app.users.все() if u.id == deal.менеджер), None)
        tasks = app.tasks.получитьПоСделке(id)
        task = next((t for t in tasks if t.статус == 'Открыта'), None)

        box = ttk.LabelFrame(self.body, text='Сведения о сделке и контрагенте', padding=12)
        box.pack(fill='x', pady=(14, 0))
        rows = [
            ('Номер сделки', f'Сделка №{id}', TEXT, False),
            ('Бюджет / Сумма', f'{money(deal.сумма)} руб.', GREEN, True),
            ('Ответственный', manager.фио if manager else '—', TEXT, False),
            ('Контактное лицо (ЛПР)', client.контактноеЛицо, TEXT, False),
            ('Телефон / Email', f'{client.телефон} | {client.email}', TEXT, False),
            ('Ближайшая задача',
             (f'📌 {task.описание} ({short_date(task.срок)})' if task else 'нет'),
             RED, True),
            ('Краткое описание', deal.описание or '—', TEXT, False),
        ]
        for i, (label, value, color, strong) in enumerate(rows):
            line = tk.Frame(box, bg=BG)
            line.pack(fill='x', pady=(0 if i == 0 else 3))
            tk.Label(line, text=f'{label}:', bg=BG, fg=MUTED, font=(FONT, 10),
                     anchor='w', width=24).pack(side='left')
            tk.Label(line, text=value, bg=BG, fg=color,
                     font=(FONT, 10, 'bold' if strong else 'normal'),
                     anchor='w').pack(side='left', fill='x', expand=True)
            if i < len(rows) - 1:
                tk.Frame(box, height=1, bg='#f0f0f0').pack(fill='x', pady=(4, 2))

        row = tk.Frame(self.body, bg=BG)
        row.pack(fill='x', pady=(18, 0))
        holder = tk.Frame(row, bg=BG)
        holder.pack(anchor='center')
        self.button(holder, '→ Перейти к этапам сделки',
                    lambda: self._open(id), 'primary').pack(side='left', padx=(0, 10))
        self.button(holder, 'Закрыть', self.close, 'secondary').pack(side='left')

        editable = (app.auth.user.роль == ROLES[0] and app.auth.user.id == deal.менеджер)
        rights = 'Полный доступ' if editable else 'Только просмотр'
        self.statusbar(self.w, f'Карточка №{id} загружена | Права: {rights}')

    @staticmethod
    def _reject_stage(app, id):
        for entry in app.history.получить(id):
            if entry.комментарий.startswith('Этап: '):
                stage = entry.комментарий[6:]
                if stage != 'Отказ' and stage in STAGES[:4]:
                    return STAGES.index(stage) + 1
        return 1

    def _open(self, id):
        self.app.create(ОкноСделки, id)
        self.close()


class ОкноНовойСделки(Window):
    def __init__(self, app):
        super().__init__(app, 'Новая сделка — CRM «Клиентская база»', '650x560')
        box = ttk.LabelFrame(self.body, text='Параметры новой сделки', padding=12)
        box.pack(fill='both', expand=True)
        self.clients = {f'{c.id} — {c.названиеКомпании}': c.id for c in app.clients.все()}
        choices = tuple(self.clients) or ('',)
        self.title_var = tk.StringVar()
        self.client_var = tk.StringVar(value=choices[0])
        self.amount_var = tk.StringVar()
        self.stage_var = tk.StringVar(value=STAGES[0])
        self.manager_var = tk.StringVar(value=app.auth.user.фио)

        self._field(box, 'Название сделки:', self.title_var)
        self._combo(box, 'Контрагент (выбор из базы):', self.client_var, choices)
        two = tk.Frame(box, bg=BG)
        two.pack(fill='x')
        left = tk.Frame(two, bg=BG)
        left.pack(side='left', fill='both', expand=True, padx=(0, 6))
        right = tk.Frame(two, bg=BG)
        right.pack(side='left', fill='both', expand=True, padx=(6, 0))
        self._field(left, 'Бюджет / Сумма (руб.):', self.amount_var)
        self._combo(right, 'Начальный этап:', self.stage_var, STAGES[:3])
        self._combo(box, 'Ответственный менеджер:', self.manager_var,
                    (app.auth.user.фио,))
        tk.Label(box, text='Первичная заметка:', bg=BG, fg=TEXT, font=(FONT, 10),
                 anchor='w').pack(fill='x', pady=(8, 3))
        self.note_text = tk.Text(box, height=4, font=(FONT, 10), bg='white', fg=TEXT,
                                 relief='solid', bd=1, highlightthickness=0,
                                 insertbackground=TEXT)
        self.note_text.pack(fill='both', expand=True)
        self.buttons([
            ('Создать сделку', self.save, 'primary'),
            ('Отмена', self.close, 'secondary'),
        ], align='center')

    def _field(self, parent, label, var):
        tk.Label(parent, text=label, bg=BG, fg=TEXT, font=(FONT, 10),
                 anchor='w').pack(fill='x', pady=(8, 3))
        ttk.Entry(parent, textvariable=var).pack(fill='x')

    def _combo(self, parent, label, var, values):
        tk.Label(parent, text=label, bg=BG, fg=TEXT, font=(FONT, 10),
                 anchor='w').pack(fill='x', pady=(8, 3))
        combo = ttk.Combobox(parent, textvariable=var, values=list(values),
                             state='readonly')
        combo.pack(fill='x')

    def save(self):
        title, client, amount, stage, manager, note = self.values()
        if client not in self.clients:
            raise ValueError('Сначала добавьте контрагента.')
        self.app.deal_service.создатьСделку(title, self.clients[client], amount, stage,
                                            self.app.auth.user.id, note)
        self.app.refresh()
        self.close()

    def values(self):
        return [self.title_var.get().strip(), self.client_var.get().strip(),
                self.amount_var.get().strip(), self.stage_var.get().strip(),
                self.manager_var.get().strip(),
                self.note_text.get('1.0', 'end').strip()]


class ОкноКарточкиКлиента(Window):
    def __init__(self, app):
        super().__init__(app, 'Новый контрагент — CRM «Клиентская база»', '560x520')
        box = ttk.LabelFrame(self.body, text='Реквизиты контрагента', padding=12)
        box.pack(fill='both', expand=True)
        sources = tuple(r[0] for r in app.db.rows(
            "SELECT value FROM settings WHERE kind='Источник'")) or None
        self.f = self.fields([
            ('Название организации:', '', None, False),
            ('Контактное лицо (ФИО):', '', None, False),
            ('Телефон для связи:', '', None, False),
            ('Электронная почта:', '', None, False),
            ('Источник лида:', sources[0] if sources else '', sources, False),
        ], parent=box)
        self.buttons([
            ('Сохранить', self.save, 'success'),
            ('Отмена', self.close, 'secondary'),
        ], align='center')

    def save(self):
        self.app.client_service.создатьКарточкуКлиента(*self.values())
        self.app.refresh()
        self.close()

    def values(self):
        return [v.get().strip() for v in self.f.values()]


class ОкноСделки(Window):
    def __init__(self, app, id):
        self.id = id
        self.note = None
        super().__init__(app, self._title(app), '1080x760')
        self.render()

    def _title(self, app):
        deal = app.deals.найтиПоНомеру(self.id)
        client = app.clients.найтиПоId(deal.клиент)
        return f'Сделка №{deal.id} — {client.названиеКомпании} — [ОкноСделки: {deal.текущийЭтап}]'

    def render(self):
        app = self.app
        self.w.title(self._title(app))
        for child in self.body.winfo_children():
            child.destroy()

        deal = app.deal_service.получитьСделку(self.id)
        client = app.client_service.получитьКлиента(deal)
        manager = next((u for u in app.users.все() if u.id == deal.менеджер), None)
        editable = app.auth.user.роль == ROLES[0] and app.auth.user.id == deal.менеджер
        closed = deal.текущийЭтап in STAGES[3:]

        meta = tk.Frame(self.body, bg=BG)
        meta.pack(fill='x')
        head = tk.Frame(meta, bg=BG)
        head.pack(side='left')
        for text, color, bold in (
                ('Сделка: № ', TEXT, True), (str(deal.id), TEXT, True),
                (' | Сумма: ', TEXT, True), (f'{money(deal.сумма)} руб.', GREEN, True)):
            tk.Label(head, text=text, bg=BG, fg=color,
                     font=(FONT, 12, 'bold' if bold else 'normal')).pack(side='left')
        tk.Label(meta, text=f'Ответственный: {manager.фио if manager else "—"}',
                 bg=BG, fg=TEXT, font=(FONT, 12)).pack(side='right')

        self._chips(deal)

        wrap = tk.Frame(self.body, bg=BG, highlightbackground=BORDER,
                        highlightthickness=1)
        wrap.pack(fill='both', expand=True, pady=(12, 0))
        inner = tk.Frame(wrap, bg=BG, padx=12, pady=12)
        inner.pack(fill='both', expand=True)

        panels = tk.Frame(inner, bg=BG)
        panels.pack(fill='x')
        self._panel(panels, 'Данные контрагента:', [
            (client.названиеКомпании, TEXT, True, False),
            (f'ЛПР: {client.контактноеЛицо}', TEXT, False, False),
            (f'Телефон: {client.телефон}', TEXT, False, False),
            (f'E-mail: {client.email}', TEXT, False, False),
            (f'Источник: {client.источник}', MUTED, False, True),
            (f'Карточка создана: {full_date(deal.датаСоздания)}', MUTED, False, False),
        ])
        closed_at = None
        for entry in reversed(app.history.получить(deal.id)):
            if entry.комментарий.startswith('Сделка закрыта'):
                closed_at = full_date(entry.дата.split(' ')[0])
                break
        if deal.текущийЭтап == 'Победа':
            document = f'Договор № Д-{deal.id} (подписан)'
            tail = (f'Дата закрытия: {closed_at or full_date(deal.датаСоздания)}',
                    RED, True)
        elif deal.текущийЭтап == 'Отказ':
            document = 'Не подписан'
            tail = ('Причина: не указана', RED, True)
        else:
            document = 'Пока не оформлен'
            open_task = next((t for t in app.tasks.получитьПоСделке(deal.id)
                              if t.статус == 'Открыта'), None)
            tail = (f'Следующий контакт: {full_date(open_task.срок)}'
                    if open_task else 'Следующий контакт: по договоренности',
                    ORANGE, True)
        self._panel(panels, 'Параметры сделки:', [
            (f'Сумма: {money(deal.сумма)} руб.', GREEN, True, False),
            (f'Предмет: {deal.названиеСделки}', TEXT, False, False),
            ('Условия: Уточняются', TEXT, False, False),
            (f'Документ: {document}', TEXT, False, False),
            (tail[0], tail[1], tail[2], True),
        ])
        self._task_panel(panels, deal)

        tk.Label(inner, text='История изменений и комментариев:', bg=BG, fg=BLUE_DARK,
                 font=(FONT, 11, 'bold'), anchor='w').pack(fill='x', pady=(14, 5))
        table = ttk.Treeview(inner, columns=('date', 'user', 'comment'), show='headings',
                             height=6)
        table.pack(fill='both', expand=True)
        for col, label, width in (('date', 'Дата и время', 130), ('user', 'Сотрудник', 150),
                                  ('comment', 'Событие / Комментарий', 620)):
            table.heading(col, text=label)
            table.column(col, width=width, anchor='w')
        users = {u.id: u.фио for u in app.users.все()}
        for entry in app.history.получить(deal.id):
            table.insert('', 'end', values=(stamp(entry.дата),
                                            users.get(entry.сотрудник, ''),
                                            entry.комментарий))

        if editable and not closed:
            line = tk.Frame(inner, bg=BG)
            line.pack(fill='x', pady=(10, 0))
            self.note = PlaceholderEntry(line, placeholder='Введите новую заметку по сделке...')
            self.note.pack(side='left', fill='x', expand=True, padx=(0, 8))
            self.button(line, 'Добавить заметку', self.note_save, 'secondary').pack(side='left')

        self._actions(deal, editable, closed)
        self._deal_status(deal)

    def _chips(self, deal):
        row = tk.Frame(self.body, bg=BG)
        row.pack(fill='x', pady=(10, 0))
        current = deal.текущийЭтап
        rejected_at = self._rejected_stage(deal) if current == 'Отказ' else None
        for i, stage in enumerate(STAGES[:4]):
            row.columnconfigure(i, weight=1, uniform='chip')
            if current == 'Отказ':
                if rejected_at is not None and i < rejected_at:
                    bg, text = CHIP_DONE, f'✓ {i + 1}. {stage}'
                elif rejected_at is not None and i == rejected_at:
                    bg, text = CHIP_REJECT, f'✕ Отказ на этапе {i + 1}'
                else:
                    bg, text = CHIP_FUTURE, f'{i + 1}. {stage}'
            elif current == 'Победа':
                bg = CHIP_DONE
                text = f'✓ {i + 1}. {stage}'
                if i == 3:
                    text += ' (ЗАВЕРШЕНА)'
            else:
                idx = STAGES.index(current)
                if i < idx:
                    bg, text = CHIP_DONE, f'✓ {i + 1}. {stage}'
                elif i == idx:
                    bg, text = CHIP_CURRENT, f'→ {i + 1}. {stage} (ТЕКУЩИЙ)'
                else:
                    bg, text = CHIP_FUTURE, f'{i + 1}. {stage}'
            fg = TEXT if bg == CHIP_FUTURE else 'white'
            tk.Label(row, text=text, bg=bg, fg=fg, font=(FONT, 10, 'bold'),
                     pady=9).grid(row=0, column=i, sticky='nsew', padx=2)

    def _rejected_stage(self, deal):
        for entry in self.app.history.получить(deal.id):
            if entry.комментарий.startswith('Этап: '):
                stage = entry.комментарий[6:]
                if stage != 'Отказ':
                    return STAGES.index(stage) if stage in STAGES else None
        return None

    def _panel(self, parent, title, lines, style='TLabelframe'):
        box = ttk.LabelFrame(parent, text=title, padding=12, style=style)
        box.pack(side='left', fill='both', expand=True, padx=(0, 7))
        for text, fg, strong, gap in lines:
            if gap:
                tk.Frame(box, height=10, bg=BG).pack()
            tk.Label(box, text=text, bg=BG, fg=fg,
                     font=(FONT, 10, 'bold' if strong else 'normal'),
                     anchor='w', justify='left', wraplength=250).pack(fill='x')
        return box

    def _task_panel(self, parent, deal):
        style = ttk.Style(self.w)
        style.configure('Task.TLabelframe', background=BG, bordercolor='#e0a800',
                        borderwidth=1, padding=12)
        style.configure('Task.TLabelframe.Label', background=BG, foreground=ORANGE,
                        font=(FONT, 10, 'bold'))
        box = ttk.LabelFrame(parent, text='Оперативная задача:', padding=12,
                             style='Task.TLabelframe')
        box.pack(side='left', fill='both', expand=True, padx=(7, 0))
        tasks = self.app.tasks.получитьПоСделке(deal.id)
        open_task = next((t for t in tasks if t.статус == 'Открыта'), None)
        last_task = open_task or (tasks[-1] if tasks else None)
        if deal.текущийЭтап == 'Отказ':
            closed_at = None
            for entry in reversed(self.app.history.получить(deal.id)):
                if entry.комментарий == 'Сделка закрыта (Отказ)':
                    closed_at = full_date(entry.дата.split(' ')[0])
                    break
            rows = [('✕ Все задачи отменены', RED, True, False),
                    (f'Закрыто: {closed_at or full_date(deal.датаСоздания)}',
                     TEXT, False, False),
                    ('✕ Сделка закрыта без реализации', RED, True, True)]
        elif last_task is None:
            rows = [('Задач не назначено', TEXT, False, False),
                    ('Сформировано СервисомЗадач', MUTED, False, False)]
        elif deal.текущийЭтап == 'Победа':
            rows = [(last_task.описание, TEXT, True, False),
                    (f'Срок: {full_date(last_task.срок)}', TEXT, False, False),
                    ('Сформировано СервисомЗадач', MUTED, False, False),
                    ('✔ Оплата подтверждена (100%)', GREEN, True, True)]
        else:
            mark = '📌 ' if last_task.статус == 'Открыта' else '✔ '
            status_text, status_color = {
                'Открыта': ('☐ Задача ожидает выполнения', ORANGE),
                'Выполнена': ('✔ Задача выполнена', GREEN),
                'Отменена': ('✕ Задача отменена', RED),
            }.get(last_task.статус, (last_task.статус, TEXT))
            rows = [(f'{mark}{last_task.описание}', TEXT, True, False),
                    (f'Срок: {full_date(last_task.срок)}', TEXT, False, False),
                    ('Сформировано СервисомЗадач', MUTED, False, False),
                    (status_text, status_color, True, True)]
        for text, fg, strong, gap in rows:
            if gap:
                tk.Frame(box, height=10, bg=BG).pack()
            tk.Label(box, text=text, bg=BG, fg=fg,
                     font=(FONT, 10, 'bold' if strong else 'normal'),
                     anchor='w', justify='left', wraplength=250).pack(fill='x')

    def _actions(self, deal, editable, closed):
        row = tk.Frame(self.body, bg=BG)
        row.pack(fill='x', pady=(14, 0))
        if closed:
            if deal.текущийЭтап == 'Победа':
                text, fg = '🎉 Сделка успешно реализована (Победа)', GREEN
            else:
                text, fg = '✕ Сделка закрыта без реализации (Отказ)', RED
            tk.Label(row, text=text, bg=BG, fg=fg, font=(FONT, 11, 'bold'),
                     highlightthickness=1, highlightbackground=fg,
                     highlightcolor=fg, padx=16, pady=9).pack(side='left')
        elif editable:
            idx = STAGES.index(deal.текущийЭтап)
            next_stage = STAGES[idx + 1]
            self.button(row, f'→ Перевести на «{idx + 2}. {next_stage}»',
                        lambda: self.перевестиНаЭтап(next_stage), 'primary').pack(
                side='left', padx=(0, 8))
            self.button(row, '✓ Отметить победу',
                        lambda: self.перевестиНаЭтап('Победа'), 'success').pack(
                side='left', padx=(0, 8))
            self.button(row, 'Закрыть (Отказ)',
                        lambda: self.перевестиНаЭтап('Отказ'), 'warning').pack(side='left')
        self.button(row, 'Назад к списку', self.close, 'secondary').pack(side='right')

    def _deal_status(self, deal):
        history = self.app.history.получить(deal.id)
        changed = stamp(history[0].дата) if history else full_date(deal.датаСоздания)
        rights = 'Полный доступ' if (
            self.app.auth.user.роль == ROLES[0] and self.app.auth.user.id == deal.менеджер
        ) else 'Только просмотр'
        if deal.текущийЭтап == 'Победа':
            text = ('Этап 4 из 4: Сделка успешно реализована | '
                    'Данные переданы в СервисАналитики')
        elif deal.текущийЭтап == 'Отказ':
            text = ('Статус: Закрыта (Отказ) | Редактирование заблокировано | '
                    'Данные зафиксированы в аудите')
        else:
            idx = STAGES.index(deal.текущийЭтап)
            name = STATUS_STAGE.get(deal.текущийЭтап, deal.текущийЭтап)
            text = (f'Этап {idx + 1} из 4: {name} | Права: {rights} | '
                    f'Изменено: {changed}')
        self.statusbar(self.w, text)

    def complete(self, id):
        self.app.task_service.завершитьЗадачу(id)
        self.render()

    def note_save(self):
        self.app.deal_service.добавитьЗаметку(self.id, self.note.value())
        self.render()

    def перевестиНаЭтап(self, stage):
        if not messagebox.askyesno('Подтверждение',
                                   f'Перевести сделку на этап «{stage}»?', parent=self.w):
            return
        self.app.deal_service.перевестиНаЭтап(self.id, stage)
        self.app.refresh()
        self.render()
        messagebox.showinfo('CRM', 'Этап успешно изменен', parent=self.w)

    def close(self):
        self.w.destroy()


class ОкноОтчетовИАналитики(Window):
    def __init__(self, app):
        role = app.auth.user.роль
        super().__init__(app, f'Аналитические отчеты — [{role}]', '860x977')
        top = tk.Frame(self.body, bg=BG)
        top.pack(fill='x')
        tk.Label(top, text='Период:', bg=BG, fg=TEXT, font=(FONT, 10)).pack(side='left')
        self.period = ttk.Combobox(top, values=self._periods(), state='readonly', width=16)
        self.period.set(self._periods()[0])
        self.period.pack(side='left', padx=(4, 14))
        tk.Label(top, text='Отдел:', bg=BG, fg=TEXT, font=(FONT, 10)).pack(side='left')
        self.department = ttk.Combobox(top, values=['Все отделы'], state='readonly', width=14)
        self.department.set('Все отделы')
        self.department.pack(side='left', padx=(4, 14))
        self.button(top, 'Сформировать', self.render, 'primary').pack(side='right')
        self.period.bind('<<ComboboxSelected>>', lambda e: self.safe(self.render))

        bottom = tk.Frame(self.body, bg=BG)
        bottom.pack(fill='x', side='bottom', pady=(12, 0))
        self.button(bottom, '📊 Сохранить отчет в Excel', self.export, 'success').pack(side='left')
        self.button(bottom, 'Назад', self.close, 'secondary').pack(side='right')

        self.result = tk.Frame(self.body, bg=BG)
        self.result.pack(fill='both', expand=True, pady=(12, 0))
        self.statusbar(self.w, 'Готово')
        self.render()

    def _periods(self):
        periods = []
        keys = {}
        today = date.today()
        for offset in range(12):
            month = today.month - offset
            year = today.year
            while month <= 0:
                month += 12
                year -= 1
            label = f'{MONTHS_NOM[month - 1]} {year}'
            periods.append(label)
            keys[label] = f'{year:04d}-{month:02d}'
        periods.append('Все периоды')
        keys['Все периоды'] = ''
        self._period_keys = keys
        return periods

    def _period_key(self):
        if not hasattr(self, '_period_keys'):
            self._periods()
        return self._period_keys.get(self.period.get(), '')

    def render(self):
        if not self.app.auth.проверитьДоступ(self.app.auth.user, 'reports'):
            raise ValueError('Нет прав на отчеты.')
        import time
        t0 = time.perf_counter()
        report = self.app.analytics.сформироватьОтчет(self._period_key())
        elapsed = time.perf_counter() - t0
        data = report.данные

        for child in self.result.winfo_children():
            child.destroy()

        plan_total = PLAN_EMPLOYEE * max(1, len(data['employees']))
        revenue = Decimal(data['revenue'])
        revenue_delta = (revenue - plan_total) / plan_total * 100 if plan_total else Decimal(0)
        conversion = Decimal(str(data['conversion']))
        conversion_note = ('Высокая' if conversion >= 30 else
                           'Средняя' if conversion >= 15 else 'Низкая')
        avg_note = self._average_note()

        cards = tk.Frame(self.result, bg=BG)
        cards.pack(fill='x')
        delta_sign = '▲' if revenue_delta >= 0 else '▼'
        delta_color = GREEN if revenue_delta >= 0 else ORANGE
        for title, value, vcolor, note, ncolor, border in (
                ('ВЫРУЧКА:', f'{money(revenue)} руб.', GREEN,
                 f'{delta_sign} {abs(revenue_delta):.1f}% к плану', delta_color, GREEN),
                ('СДЕЛОК ЗАКРЫТО:', f'{data["closed"]} шт.', BLUE,
                 f'План: {PLAN_DEALS} шт.', MUTED, BLUE),
                ('КОНВЕРСИЯ:', f'{data["conversion"]}%', ORANGE,
                 conversion_note, ORANGE, '#ffb900'),
                ('СРЕДНИЙ ЧЕК:', f'{money(data["average"])} руб.', '#b4009f',
                 avg_note, GREEN, '#b4009f'),
        ):
            card = tk.Frame(cards, bg=BG, highlightthickness=2,
                            highlightbackground=border)
            card.pack(side='left', fill='both', expand=True, padx=(0, 8))
            inner = tk.Frame(card, bg=BG)
            inner.pack(fill='both', expand=True, padx=12, pady=10)
            tk.Label(inner, text=title, bg=BG, fg=TEXT,
                     font=(FONT, 10, 'bold')).pack(anchor='w')
            tk.Label(inner, text=value, bg=BG, fg=vcolor,
                     font=(FONT, 16, 'bold')).pack(anchor='w', pady=(8, 0))
            tk.Label(inner, text=note, bg=BG, fg=ncolor,
                     font=(FONT, 9)).pack(anchor='w', pady=(6, 0))

        tk.Label(self.result, text='Сводная таблица результативности сотрудников:',
                 bg=BG, fg=TEXT, font=(FONT, 11, 'bold'),
                 anchor='w').pack(fill='x', pady=(16, 6))

        employees, rows = self._employees(data)
        total_won = sum(r[1] for r in employees)
        total_sum = sum((r[2] for r in employees), Decimal(0))
        total_plan = PLAN_EMPLOYEE * max(1, len(employees))
        total_plan_pct = (float(total_sum) / float(total_plan) * 100) if total_plan else 0.0
        headers = ('Сотрудник', 'Сделок', 'Сумма', 'План', 'Конверсия')
        col_w = (240, 90, 170, 90, 120)
        anchors = ('w', 'e', 'e', 'e', 'e')

        table = tk.Frame(self.result, bg=BORDER, highlightthickness=1,
                         highlightbackground=BORDER)
        table.pack(fill='x')
        body = tk.Frame(table, bg=BG)
        body.pack(fill='x', padx=1, pady=1)
        for i, w in enumerate(col_w):
            body.columnconfigure(i, minsize=w, weight=0)

        all_rows = [(headers, '#e1e1e1', True, [TEXT] * 5)]
        for (name, won, sum_str, plan_str, conv_str) in rows:
            try:
                plan_pct = float(plan_str.rstrip('%')) if plan_str.endswith('%') else 0.0
            except ValueError:
                plan_pct = 0.0
            good = plan_pct >= 100
            all_rows.append(((name, str(won), sum_str, plan_str, conv_str),
                             BG, False,
                             [TEXT, TEXT, GREEN if good else TEXT, TEXT,
                              GREEN if good else TEXT]))
        all_rows.append((('ИТОГО ПО ОТДЕЛУ', str(total_won),
                          f'{money(total_sum)} руб.',
                          f'{total_plan_pct:.0f}%', f'{data["conversion"]}%'),
                         '#e1e1e1', True,
                         [TEXT, TEXT, GREEN if total_plan_pct >= 100 else TEXT,
                          TEXT, GREEN if total_plan_pct >= 100 else TEXT]))
        for r, (values, bg, bold, fgs) in enumerate(all_rows):
            for c, (val, anc) in enumerate(zip(values, anchors)):
                tk.Label(body, text=val, bg=bg, fg=fgs[c],
                         font=(FONT, 10, 'bold' if bold else 'normal'),
                         anchor=anc, padx=8, pady=5).grid(
                    row=r, column=c, sticky='ew' if c == 0 else 'e')

        tk.Label(self.result, text='График конверсии по этапам воронки:',
                 bg=BG, fg=TEXT, font=(FONT, 11, 'bold'),
                 anchor='w').pack(fill='x', pady=(16, 6))
        chart_box = tk.Frame(self.result, bg=BG, highlightthickness=1,
                             highlightbackground='#c8c8c8')
        chart_box.pack(fill='x')
        chart = tk.Frame(chart_box, bg=BG)
        chart.pack(fill='x', padx=14, pady=12)
        base = data['counts'].get(STAGES[0], 0) or data['total'] or 1
        for i, stage in enumerate(STAGES[:4]):
            count = data['counts'].get(stage, 0)
            pct = 100 * count / base
            tk.Label(chart, text=f'{i + 1}. {stage} ({count})', bg=BG, fg=TEXT,
                     font=(FONT, 10), width=22, anchor='w').grid(
                row=i, column=0, sticky='w', pady=5)
            if i == 0:
                vline = tk.Frame(chart, width=1, bg='#333333')
                vline.grid(row=0, column=1, rowspan=4, sticky='ns',
                           padx=(4, 6))
                vline.pack_propagate(False)
            track = tk.Canvas(chart, height=24, width=400, bg='#eeeeee',
                              highlightthickness=0)
            track.grid(row=i, column=2, sticky='w', pady=5)
            track.create_rectangle(0, 0, 400 * pct / 100, 24,
                                   fill=STAGE_COLORS[i], outline='')
            text = f'{pct:.0f}%' if abs(pct - round(pct)) < 1e-9 else f'{pct:.1f}%'
            tk.Label(chart, text=text, bg=BG, fg=STAGE_COLORS[i],
                     font=(FONT, 10, 'bold'), width=8, anchor='w').grid(
                row=i, column=3, sticky='w', pady=5)
        scale = tk.Frame(chart, bg=BG, width=400, height=18)
        scale.grid(row=4, column=2, sticky='w', pady=(6, 0))
        scale.pack_propagate(False)
        for x, label, anchor in ((0, '0%', 'w'), (200, '50%', 'center'),
                                 (400, '100%', 'e')):
            tk.Label(scale, text=label, bg=BG, fg=MUTED, font=(FONT, 9)).place(
                x=x, y=9, anchor=anchor)

        self._export_rows = [
            ['Показатель', 'Значение'],
            ['Выручка', f'{money(revenue)} руб.'],
            ['Сделок закрыто', data['closed']],
            ['Конверсия', f'{data["conversion"]}%'],
            ['Средний чек', f'{money(data["average"])} руб.'],
            [],
            ['Сотрудник', 'Сделок', 'Сумма', 'План', 'Конверсия'],
        ] + [list(r) for r in rows] + [
            [],
            ['Этап', 'Количество'],
        ] + [[stage, data['counts'].get(stage, 0)] for stage in STAGES[:4]]

        self._status_label.configure(text=(
            f'Отчет сформирован за {elapsed:.2f} с | Записей: {data["closed"]} | Готово'))

    def _average_note(self):
        today = date.today()
        month = today.month - 1
        year = today.year
        if month == 0:
            month, year = 12, year - 1
        key = f'{year:04d}-{month:02d}'
        won = [d for d in self.app.deals.все()
               if d.текущийЭтап == 'Победа' and d.датаСоздания.startswith(key)]
        if not won:
            return 'Нет данных за прошлый месяц'
        average = sum((d.сумма for d in won), Decimal(0)) / len(won)
        return f'Период: {MONTHS_SHORT[month - 1]} {year} — {money(average)} руб.'

    def _employees(self, data):
        deals = self.app.deals.все()
        period = self._period_key()
        if period:
            deals = [d for d in deals if d.датаСоздания.startswith(period)]
        users = {u.фио: u for u in self.app.users.все()}
        employees, rows = [], []
        for name, won_count, revenue in data['employees']:
            manager = users.get(name)
            total = sum(1 for d in deals if manager and d.менеджер == manager.id)
            value = Decimal(str(revenue))
            conv = f'{100 * won_count / total:.0f}%' if total else '—'
            plan = f'{(value / PLAN_EMPLOYEE * 100):.0f}%' if PLAN_EMPLOYEE else '—'
            employees.append((name, won_count, value))
            rows.append((name, won_count, f'{money(value)} руб.', plan, conv))
        return employees, rows

    def export(self):
        from .xlsx import save_xlsx
        path = filedialog.asksaveasfilename(parent=self.w, defaultextension='.xlsx',
                                            filetypes=[('Excel', '*.xlsx')])
        if not path:
            return
        save_xlsx(path, getattr(self, '_export_rows', [['Показатель', 'Значение']]))
