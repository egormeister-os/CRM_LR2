import tkinter as tk
from tkinter import ttk,messagebox,filedialog
import csv
from services import STAGES,ROLES
BLUE='#087ac1'; COLORS=['#087ac1','#d74b09','#a800ad','#08783b','#a52525']
class Window:
    def __init__(self,app,title,size='700x430',root=False):
        self.app=app; self.w=app.root if root else tk.Toplevel(app.root); self.w.title(title+' — CRM «Клиентская база»'); self.w.geometry(size); self.w.configure(bg='#f1f3f5')
        tk.Label(self.w,text=title,bg=BLUE,fg='white',font=('Arial',13,'bold'),anchor='w',padx=12,pady=8).pack(fill='x')
        self.body=ttk.Frame(self.w,padding=12); self.body.pack(fill='both',expand=True)
    def button(self,parent,text,command): return ttk.Button(parent,text=text,command=lambda:self.safe(command))
    def safe(self,fn):
        try: return fn()
        except Exception as e: messagebox.showerror('Ошибка',str(e),parent=self.w)
    def fields(self,items):
        result={}
        for i,(name,default,options,secret) in enumerate(items):
            ttk.Label(self.body,text=name).grid(row=i,column=0,sticky='w',pady=5,padx=4); v=tk.StringVar(value=default); result[name]=v
            widget=ttk.Combobox(self.body,textvariable=v,values=options,state='readonly') if options else ttk.Entry(self.body,textvariable=v,show='*' if secret else '')
            widget.grid(row=i,column=1,sticky='ew',pady=5,padx=4)
        self.body.columnconfigure(1,weight=1); return result
    def values(self): return [v.get().strip() for v in self.f.values()]
    def close(self): self.w.destroy()
class ОкноАвторизации(Window):
    def __init__(self,app):
        super().__init__(app,'Авторизация','460x300',True)
        self.f=self.fields([('Логин / Email','',None,False),('Пароль','',None,True)])
        self.remember=tk.BooleanVar(); ttk.Checkbutton(self.body,text='Запомнить логин',variable=self.remember).grid(row=2,column=1,sticky='w')
        self.button(self.body,'Вход',self.войти).grid(row=3,column=0,pady=15); self.button(self.body,'Регистрация',self.registration).grid(row=3,column=1,sticky='w'); self.button(self.body,'Отмена',self.close).grid(row=4,column=1,sticky='e')
        self.w.bind('<Return>',lambda e:self.safe(self.войти)); self.f['Логин / Email'].set(app.last_login); self.remember.set(bool(app.last_login))
    def войти(self):
        login,pw=self.values(); self.app.auth.войти(login,pw); self.app.last_login=login if self.remember.get() else ''; self.app.show_main()
    def registration(self): messagebox.showinfo('Регистрация','Регистрацию сотрудников выполняет системный администратор. Войдите под его учетной записью.',parent=self.w)
class ОкноРегистрации(Window):
    def __init__(self,app):
        super().__init__(app,'Регистрация нового сотрудника','530x400'); self.f=self.fields([('ФИО сотрудника','',None,False),('Корпоративный Email','',None,False),('Должность / Роль',ROLES[0],ROLES,False),('Пароль','',None,True),('Повторите пароль','',None,True)])
        self.agree=tk.BooleanVar(); ttk.Checkbutton(self.body,text='Согласен с политикой безопасности',variable=self.agree).grid(row=5,column=1,sticky='w'); self.button(self.body,'Зарегистрировать',self.save).grid(row=6,column=1,pady=15); self.button(self.body,'Назад',self.close).grid(row=6,column=0)
    def save(self):
        n,l,r,p,p2=self.values()
        if p!=p2 or not self.agree.get(): raise ValueError('Подтвердите пароль и согласие.')
        if not self.app.auth.проверитьДоступ(self.app.auth.user,'admin'): raise ValueError('Нет прав.')
        self.app.auth.зарегистрировать(n,l,p,r); messagebox.showinfo('CRM','Сотрудник зарегистрирован',parent=self.w); self.close()
class ГлавноеОкно(Window):
    def __init__(self,app):
        super().__init__(app,'Рабочий стол', '1200x730',True); self.user=app.auth.user; self.query=tk.StringVar(); self.only=tk.BooleanVar(); self.refresh()
    def refresh(self):
        for c in self.body.winfo_children(): c.destroy()
        bar=ttk.Frame(self.body); bar.pack(fill='x'); ttk.Label(bar,text=f'{self.user.фио} | {self.user.роль}').pack(side='right'); self.button(bar,'Выход',self.app.logout).pack(side='right',padx=5)
        if self.user.роль==ROLES[2]:
            self.button(bar,'Регистрация сотрудника',lambda:self.app.create(ОкноРегистрации)).pack(side='left'); self.button(bar,'Справочники',lambda:self.app.create(ОкноСправочников)).pack(side='left'); table=ttk.Treeview(self.body,columns=('name','role','login'),show='headings'); table.pack(fill='both',expand=True,pady=10)
            for col,label in zip(('name','role','login'),('ФИО','Роль','Логин')): table.heading(col,text=label)
            for u in self.app.users.все(): table.insert('','end',values=(u.фио,u.роль,u.логин))
            self.button(bar,'Обновить',self.refresh).pack(side='left'); return
        if self.user.роль==ROLES[0]:
            self.button(bar,'+ Новая сделка',lambda:self.app.create(ОкноНовойСделки)).pack(side='left'); self.button(bar,'+ Контрагент',lambda:self.app.create(ОкноКарточкиКлиента)).pack(side='left'); self.button(bar,'Клиенты',lambda:self.app.create(ОкноКлиентов)).pack(side='left')
        self.button(bar,'Обновить',self.refresh).pack(side='left'); ttk.Entry(bar,textvariable=self.query,width=22).pack(side='left',padx=5); self.button(bar,'Поиск',self.refresh).pack(side='left')
        if self.user.роль==ROLES[1]: self.button(self.body,'Аналитика и отчеты',lambda:self.app.create(ОкноОтчетовИАналитики)).pack(anchor='w',pady=6); self.button(self.body,'Распределить сделки',lambda:self.app.create(ОкноРаспределения)).pack(anchor='w')
        else: ttk.Checkbutton(self.body,text='Мои сделки',variable=self.only,command=self.refresh).pack(anchor='w',pady=4)
        self.button(self.body,'Мои задачи и напоминания',lambda:self.app.create(ОкноЗадач)).pack(anchor='w'); board=ttk.Frame(self.body); board.pack(fill='both',expand=True,pady=10)
        deals=self.app.deals.все(); q=self.query.get().lower(); deals=[d for d in deals if (not self.only.get() or d.менеджер==self.user.id) and (not q or q in (d.названиеСделки+' '+self.app.clients.найтиПоId(d.клиент).названиеКомпании+' '+str(d.id)).lower())]
        for i,stage in enumerate(STAGES):
            board.columnconfigure(i,weight=1,uniform='stage'); board.rowconfigure(0,weight=1); col=tk.Frame(board,bg='#e7ebef',bd=1,relief='solid'); col.grid(row=0,column=i,sticky='nsew',padx=3); ds=[d for d in deals if d.текущийЭтап==stage]; tk.Label(col,text=f'{i+1}. {stage} ({len(ds)})',bg=COLORS[i],fg='white',pady=7,font=('Arial',10,'bold')).pack(fill='x')
            canvas=tk.Canvas(col,bg='#e7ebef',highlightthickness=0,width=170); scroll=ttk.Scrollbar(col,orient='vertical',command=canvas.yview); scroll.pack(side='right',fill='y'); canvas.pack(side='left',fill='both',expand=True); canvas.configure(yscrollcommand=scroll.set); inner=tk.Frame(canvas,bg='#e7ebef'); ident=canvas.create_window((0,0),window=inner,anchor='nw'); inner.bind('<Configure>',lambda e,c=canvas:c.configure(scrollregion=c.bbox('all'))); canvas.bind('<Configure>',lambda e,c=canvas,i=ident:c.itemconfigure(i,width=e.width))
            for d in ds:
                card=tk.Frame(inner,bg='white',bd=1,relief='solid',padx=6,pady=6); card.pack(fill='x',padx=4,pady=4); tk.Label(card,text=self.app.clients.найтиПоId(d.клиент).названиеКомпании,bg='white',font=('Arial',10,'bold'),wraplength=155).pack(anchor='w'); tk.Label(card,text=f'№{d.id} • {d.сумма:,.2f} руб.\n{d.названиеСделки}',bg='white',justify='left',wraplength=155).pack(anchor='w'); self.button(card,'Открыть карточку',lambda id=d.id:self.открытьСделку(id)).pack(fill='x')
        ttk.Label(self.body,text=f'Всего сделок: {len(deals)}   |   База: SQLite   |   Пользователь: {self.user.фио}').pack(anchor='w')
    def открытьСделку(self,id): self.app.create(ОкноОткрытияКарточки,id)
    def нажатьНоваяСделка(self): self.app.create(ОкноНовойСделки)
    def нажатьПерейтиКОтчетам(self): self.app.create(ОкноОтчетовИАналитики)
class ОкноКарточкиКлиента(Window):
    def __init__(self,app):
        super().__init__(app,'Новый контрагент','540x350'); self.f=self.fields([(n,'',None,False) for n in ('Название организации','Контактное лицо (ФИО)','Телефон для связи','Электронная почта')] + [('Источник лида','',tuple(r[0] for r in app.db.rows("SELECT value FROM settings WHERE kind='Источник'")) or None,False)]); self.button(self.body,'Сохранить',self.save).grid(row=5,column=1,pady=15); self.button(self.body,'Отмена',self.close).grid(row=5,column=0)
    def save(self): self.app.client_service.создатьКарточкуКлиента(*self.values()); self.app.refresh(); self.close()
class ОкноНовойСделки(Window):
    def __init__(self,app):
        super().__init__(app,'Новая сделка','650x400'); self.clients={f'{c.id} — {c.названиеКомпании}':c.id for c in app.clients.все()}; choices=tuple(self.clients); self.f=self.fields([('Название сделки','',None,False),('Контрагент',choices[0] if choices else '',choices or ('',),False),('Бюджет / Сумма (руб.)','',None,False),('Начальный этап',STAGES[0],STAGES[:3],False),('Ответственный менеджер',app.auth.user.фио,(app.auth.user.фио,),False),('Первичная заметка','',None,False)]); self.button(self.body,'Создать сделку',self.save).grid(row=6,column=1,pady=15); self.button(self.body,'Отмена',self.close).grid(row=6,column=0)
    def save(self):
        t,c,a,s,m,n=self.values()
        if c not in self.clients: raise ValueError('Сначала добавьте контрагента.')
        self.app.deal_service.создатьСделку(t,self.clients[c],a,s,self.app.auth.user.id,n); self.app.refresh(); self.close()
class ОкноОткрытияКарточки(Window):
    def __init__(self,app,id):
        super().__init__(app,'Открыть карточку','630x420'); d=app.deal_service.получитьСделку(id); c=app.clients.найтиПоId(d.клиент); u=next(u for u in app.users.все() if u.id==d.менеджер); tasks=app.tasks.получитьПоСделке(id); task=next((t for t in tasks if t.статус=='Открыта'),None)
        ttk.Label(self.body,text=c.названиеКомпании,font=('Arial',15,'bold')).pack(anchor='w',pady=8); ttk.Label(self.body,text=f'Номер сделки: №{id}\nНазвание: {d.названиеСделки}\nЭтап: {d.текущийЭтап}\nБюджет: {d.сумма} руб.\nОтветственный: {u.фио}\nКонтакт: {c.контактноеЛицо}\nТелефон / Email: {c.телефон} / {c.email}\nБлижайшая задача: {task.описание+" ("+task.срок+")" if task else "нет"}\nОписание: {d.описание}',justify='left',wraplength=590).pack(anchor='w',pady=8); self.button(self.body,'Перейти к этапам сделки',lambda:self.open(id)).pack(side='left'); self.button(self.body,'Закрыть',self.close).pack(side='right')
    def open(self,id): self.app.create(ОкноСделки,id); self.close()
class ОкноСделки(Window):
    def __init__(self,app,id):
        super().__init__(app,f'Сделка №{id}','1050x660'); self.id=id; self.render()
    def render(self):
        for w in self.body.winfo_children(): w.destroy()
        a=self.app; d=a.deal_service.получитьСделку(self.id); c=a.clients.найтиПоId(d.клиент); editable=a.auth.user.роль==ROLES[0] and a.auth.user.id==d.менеджер; active=d.текущийЭтап not in STAGES[3:]
        ttk.Label(self.body,text=f'{c.названиеКомпании}   |   Сумма: {d.сумма} руб.   |   {d.названиеСделки}',font=('Arial',13,'bold')).pack(anchor='w'); steps=tk.Frame(self.body); steps.pack(fill='x',pady=8)
        for i,s in enumerate(STAGES[:4]): tk.Label(steps,text=f'{i+1}. {s}',bg=COLORS[i] if s==d.текущийЭтап else '#bfc4c9',fg='white',pady=8).pack(side='left',fill='x',expand=True,padx=2)
        if d.текущийЭтап=='Отказ': ttk.Label(self.body,text='Сделка закрыта (Отказ)',foreground='#a52525').pack(anchor='w')
        panels=ttk.Frame(self.body); panels.pack(fill='x'); texts=[('Данные контрагента',f'{c.названиеКомпании}\n{c.контактноеЛицо}\n{c.телефон}\n{c.email}\nИсточник: {c.источник}'),('Параметры сделки',f'Сумма: {d.сумма} руб.\nЭтап: {d.текущийЭтап}\nДата: {d.датаСоздания}\n{d.описание}'),('Оперативная задача','')]
        for name,txt in texts:
            f=ttk.LabelFrame(panels,text=name,padding=10); f.pack(side='left',fill='both',expand=True,padx=4); ttk.Label(f,text=txt,wraplength=260,justify='left').pack(anchor='w')
            if name=='Оперативная задача':
                for task in a.tasks.получитьПоСделке(d.id)[:4]:
                    ttk.Label(f,text=f'{task.описание}\n{task.срок} | {task.статус}',wraplength=255).pack(anchor='w',pady=3)
                    if editable and task.статус=='Открыта': self.button(f,'Выполнить',lambda id=task.id:self.complete(id)).pack(anchor='w')
        ttk.Label(self.body,text='История изменений и комментариев').pack(anchor='w',pady=(12,3)); table=ttk.Treeview(self.body,columns=('date','user','comment'),show='headings',height=8); table.pack(fill='both',expand=True)
        for col,label,width in [('date','Дата и время',140),('user','Сотрудник',160),('comment','Событие / Комментарий',600)]: table.heading(col,text=label); table.column(col,width=width)
        users={u.id:u.фио for u in a.users.все()}
        for h in a.history.получить(d.id): table.insert('','end',values=(h.дата,users.get(h.сотрудник,''),h.комментарий))
        if editable:
            line=ttk.Frame(self.body); line.pack(fill='x',pady=6); self.note=ttk.Entry(line); self.note.pack(side='left',fill='x',expand=True); self.button(line,'Добавить заметку',self.note_save).pack(side='right')
        bar=ttk.Frame(self.body); bar.pack(fill='x',pady=5)
        if editable and active:
            next_stage=STAGES[STAGES.index(d.текущийЭтап)+1]; self.button(bar,'Перевести на '+next_stage,lambda:self.перевестиНаЭтап(next_stage)).pack(side='left'); self.button(bar,'Отметить победу',lambda:self.перевестиНаЭтап('Победа')).pack(side='left',padx=5); self.button(bar,'Закрыть (Отказ)',lambda:self.перевестиНаЭтап('Отказ')).pack(side='left')
        self.button(bar,'Назад к списку',self.close).pack(side='right')
    def complete(self,id): self.app.task_service.завершитьЗадачу(id); self.render()
    def note_save(self): self.app.deal_service.добавитьЗаметку(self.id,self.note.get()); self.render()
    def перевестиНаЭтап(self,stage):
        if not messagebox.askyesno('Подтверждение',f'Перевести сделку на этап «{stage}»?',parent=self.w): return
        self.app.deal_service.перевестиНаЭтап(self.id,stage); self.app.refresh(); self.render()
class ОкноОтчетовИАналитики(Window):
    def __init__(self,app):
        super().__init__(app,'Аналитические отчеты','900x650'); bar=ttk.Frame(self.body); bar.pack(fill='x'); ttk.Label(bar,text='Период (ГГГГ-ММ; пусто — все):').pack(side='left'); self.period=ttk.Entry(bar,width=12); self.period.pack(side='left'); self.button(bar,'Сформировать',self.render).pack(side='left'); self.button(bar,'Сохранить отчет в Excel',self.export).pack(side='left'); self.button(bar,'Назад',self.close).pack(side='right'); self.result=ttk.Frame(self.body); self.result.pack(fill='both',expand=True); self.render()
    def render(self):
        if not self.app.auth.проверитьДоступ(self.app.auth.user,'reports'): raise ValueError('Нет прав на отчеты.')
        self.data=self.app.analytics.сформироватьОтчет(self.period.get()).данные; d=self.data
        for w in self.result.winfo_children(): w.destroy()
        stats=ttk.Frame(self.result); stats.pack(fill='x',pady=15)
        for title,value in [('Выручка',d['revenue']+' руб.'),('Сделок закрыто',d['closed']),('Конверсия',str(d['conversion'])+'%'),('Средний чек',d['average']+' руб.')]:
            f=ttk.LabelFrame(stats,text=title,padding=12); f.pack(side='left',fill='x',expand=True,padx=3); ttk.Label(f,text=value,font=('Arial',14,'bold')).pack()
        ttk.Label(self.result,text='Сводная таблица результативности сотрудников').pack(anchor='w'); table=ttk.Treeview(self.result,columns=('name','count','revenue'),show='headings',height=5); table.pack(fill='x')
        for c,t in [('name','Сотрудник'),('count','Сделки'),('revenue','Выручка')]: table.heading(c,text=t)
        for row in d['employees']: table.insert('','end',values=row)
        ttk.Label(self.result,text='График конверсии по этапам воронки').pack(anchor='w',pady=10)
        for i,(s,n) in enumerate(d['counts'].items()):
            f=ttk.Frame(self.result); f.pack(fill='x',pady=4); ttk.Label(f,text=s,width=21).pack(side='left'); pct=100*n/d['total'] if d['total'] else 0; c=tk.Canvas(f,height=24,width=430,bg='#e5e7eb',highlightthickness=0); c.pack(side='left'); c.create_rectangle(0,0,430*pct/100,24,fill=COLORS[i],outline=''); ttk.Label(f,text=f'{n} ({pct:.1f}%)').pack(side='left',padx=8)
    def export(self):
        from .xlsx import save_xlsx
        path=filedialog.asksaveasfilename(parent=self.w,defaultextension='.xlsx',filetypes=[('Excel','*.xlsx')])
        if path:
            rows=[['Показатель','Значение']]+[[k,v] for k,v in self.data.items() if k not in ('employees','counts')]+[[],['Сотрудник','Сделки','Выручка']]+list(self.data['employees'])+[[],['Этап','Количество']]+list(self.data['counts'].items())
            save_xlsx(path,rows)

class ОкноКлиентов(Window):
    def __init__(self,app):
        super().__init__(app,'Клиенты','850x450'); table=ttk.Treeview(self.body,columns=('company','contact','phone','email','source'),show='headings'); table.pack(fill='both',expand=True)
        for c,t in zip(('company','contact','phone','email','source'),('Компания','Контакт','Телефон','Email','Источник')): table.heading(c,text=t); table.column(c,width=150)
        for c in app.clients.все(): table.insert('','end',values=(c.названиеКомпании,c.контактноеЛицо,c.телефон,c.email,c.источник))
        self.button(self.body,'Назад',self.close).pack(anchor='e')
class ОкноЗадач(Window):
    def __init__(self,app):
        super().__init__(app,'Задачи и напоминания','850x450'); self.table=ttk.Treeview(self.body,columns=('deal','desc','due','status'),show='headings'); self.table.pack(fill='both',expand=True)
        for c,t in zip(('deal','desc','due','status'),('Сделка','Задача','Срок','Статус')): self.table.heading(c,text=t)
        for d in app.deals.все():
            if app.auth.user.роль==ROLES[0] and d.менеджер!=app.auth.user.id: continue
            for t in app.tasks.получитьПоСделке(d.id): self.table.insert('','end',iid=str(t.id),values=(d.id,t.описание,t.срок,t.статус))
        self.button(self.body,'Открыть сделку',self.open).pack(side='left'); self.button(self.body,'Назад',self.close).pack(side='right')
    def open(self):
        if self.table.selection(): self.app.create(ОкноСделки,int(self.table.item(self.table.selection()[0],'values')[0]))
class ОкноРаспределения(Window):
    def __init__(self,app):
        super().__init__(app,'Распределение нагрузки','600x260'); self.ds={f'{d.id} — {d.названиеСделки}':d.id for d in app.deals.все() if d.текущийЭтап not in STAGES[3:]}; self.us={f'{u.id} — {u.фио}':u.id for u in app.users.все() if u.роль==ROLES[0]}; self.f=self.fields([('Сделка',next(iter(self.ds),''),tuple(self.ds) or ('',),False),('Менеджер',next(iter(self.us),''),tuple(self.us) or ('',),False)]); self.button(self.body,'Назначить',self.save).grid(row=2,column=1,pady=10)
    def save(self):
        d,u=self.values()
        if d not in self.ds or u not in self.us or self.app.auth.user.роль!=ROLES[1]: raise ValueError('Выберите сделку и менеджера.')
        self.app.db.write('UPDATE deals SET manager=? WHERE id=?',(self.us[u],self.ds[d])); self.app.deal_service.записатьИсторию(self.ds[d],'Изменен ответственный: '+u); self.app.refresh(); self.close()
class ОкноСправочников(Window):
    def __init__(self,app):
        super().__init__(app,'Справочники','620x400'); self.f=self.fields([('Тип','Источник',('Источник',),False),('Название','',None,False)]); self.button(self.body,'Добавить',self.save).grid(row=2,column=1,pady=6); self.list=tk.Listbox(self.body); self.list.grid(row=3,column=0,columnspan=2,sticky='nsew'); self.body.rowconfigure(3,weight=1); self.load()
    def load(self):
        self.list.delete(0,'end')
        for r in self.app.db.rows('SELECT * FROM settings ORDER BY kind,value'): self.list.insert('end',f'{r[0]}: {r[1]}')
    def save(self):
        k,v=self.values()
        if not v: raise ValueError('Введите название.')
        self.app.db.write('INSERT OR IGNORE INTO settings VALUES(?,?)',(k,v)); self.load()
