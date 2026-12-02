import hashlib,hmac,secrets,json
from datetime import date,datetime,timedelta
from decimal import Decimal,InvalidOperation
from models import Отчет
STAGES=('Контакт','Квалификация','КП / Договор','Победа','Отказ')
ROLES=('Менеджер по продажам','Руководитель отдела продаж','Системный администратор')
class СервисАвторизации:
    def __init__(self,repo): self.repo=repo; self.user=None
    def _hash(self,password,salt): return hashlib.pbkdf2_hmac('sha256',password.encode(),salt,200000).hex()
    def зарегистрировать(self,name,login,password,role):
        if not name.strip() or '@' not in login or len(password)<8 or role not in ROLES: raise ValueError('Проверьте ФИО, email, роль и пароль (от 8 символов).')
        if self.repo.найтиПоЛогину(login): raise ValueError('Логин уже существует.')
        salt=secrets.token_bytes(16); return self.repo.сохранить(name,role,login,salt.hex()+':'+self._hash(password,salt))
    def войти(self,login,password):
        u=self.repo.найтиПоЛогину(login)
        if u:
            salt,digest=u.хешПароля.split(':')
            if hmac.compare_digest(digest,self._hash(password,bytes.fromhex(salt))): self.user=u; return u
        raise ValueError('Неверный логин или пароль.')
    def проверитьДоступ(self,employee,section):
        return bool(employee and section in {ROLES[0]:('deals','clients','tasks'),ROLES[1]:('deals','clients','tasks','reports'),ROLES[2]:('admin',)}[employee.роль])
    def выйти(self): self.user=None
class СервисКлиентов:
    def __init__(self,repo): self.repo=repo
    def получитьКлиента(self,deal): return self.repo.найтиПоId(deal.клиент)
    def создатьКарточкуКлиента(self,company,contact,phone,email,source):
        if not company.strip() or not contact.strip() or not (phone.strip() or email.strip()): raise ValueError('Укажите компанию, контактное лицо и телефон или email.')
        return self.repo.сохранить(company,contact,phone,email,source)
class СервисЗадач:
    def __init__(self,repo): self.repo=repo
    def рассчитатьСрок(self,step): return (date.today()+timedelta(days=3)).isoformat()
    def создатьНапоминание(self,deal,step,due=None): return self.repo.сохранить(step,due or self.рассчитатьСрок(step),'Открыта','Обычный',deal)
    def завершитьЗадачу(self,id): self.repo.завершить(id)
class СервисАналитики:
    def __init__(self,deals,reports,users,history): self.deals=deals; self.reports=reports; self.users=users; self.history=history
    def обновитьПоказатели(self,deal): return self.показатели()
    def показатели(self,period=''):
        ds=[d for d in self.deals.все() if not period or d.датаСоздания.startswith(period)]; won=[d for d in ds if d.текущийЭтап=='Победа']; revenue=sum((d.сумма for d in won),Decimal(0)); closed=sum(d.текущийЭтап in STAGES[3:] for d in ds)
        counts={s:0 for s in STAGES[:4]}
        for d in ds:
            reached={d.текущийЭтап} | {h.комментарий.removeprefix('Этап: ') for h in self.history.получить(d.id) if h.комментарий.startswith('Этап: ')}
            idxs=[STAGES.index(s) for s in reached if s in STAGES[:4]]
            if idxs:
                for i in range(max(idxs)+1): counts[STAGES[i]]+=1
        return dict(total=len(ds),won=len(won),closed=closed,revenue=str(revenue),conversion=round(100*len(won)/len(ds),1) if ds else 0,average=str(round(revenue/len(won),2)) if won else '0',counts=counts,employees=[(u.фио,sum(d.менеджер==u.id and d.текущийЭтап=='Победа' for d in ds),str(sum((d.сумма for d in won if d.менеджер==u.id),Decimal(0)))) for u in self.users.все() if u.роль==ROLES[0]])
    def сформироватьОтчет(self,period=''):
        data=self.показатели(period); day=date.today().isoformat(); id=self.reports.сохранить('Продажи',period,day,json.dumps(data,ensure_ascii=False)); return Отчет(id,'Продажи',period,day,data)
class СервисСделок:
    def __init__(self,repo,clients,tasks,analytics,history,auth): self.repo=repo; self.clients=clients; self.tasks=tasks; self.analytics=analytics; self.history=history; self.auth=auth
    def получитьСделку(self,id):
        d=self.repo.найтиПоНомеру(id)
        if not d or not self.auth.проверитьДоступ(self.auth.user,'deals'): raise ValueError('Недостаточно прав для просмотра сделки.')
        return d
    def _edit(self,d):
        if self.auth.user.роль!=ROLES[0] or d.менеджер!=self.auth.user.id: raise ValueError('Изменять сделку может только ответственный менеджер.')
    def записатьИсторию(self,id,comment): self.history.сохранить(id,datetime.now().isoformat(sep=' ',timespec='minutes'),self.auth.user.id,comment)
    def создатьСделку(self,title,client,amount,stage,manager,note):
        try: val=Decimal(amount.replace(',','.')); assert val.is_finite() and val>0
        except (InvalidOperation,AssertionError): raise ValueError('Введите положительную сумму.')
        if self.auth.user.роль!=ROLES[0] or manager!=self.auth.user.id or not title.strip() or not self.clients.repo.найтиПоId(client) or stage not in STAGES[:3]: raise ValueError('Проверьте данные сделки и права доступа.')
        id=self.repo.сохранить(title,stage,str(val),date.today().isoformat(),client,manager,note); self.записатьИсторию(id,'Этап: '+stage); self.записатьИсторию(id,note or 'Создана сделка'); self.tasks.создатьНапоминание(id,self._step(stage)); return id
    def _step(self,stage): return {'Контакт':'Первичный звонок','Квалификация':'Подготовить коммерческое предложение','КП / Договор':'Контроль подписания договора','Победа':'Итоговые расчеты и акт'}[stage]
    def изменитьЭтап(self,d,stage): self.repo.обновить(d.id,stage)
    def закрытьСделку(self,d,итог):
        self.изменитьЭтап(d,итог)
        if итог=='Отказ': self.tasks.repo.отменить(d.id)
        else: self.tasks.repo.завершитьПоСделке(d.id)
    def перевестиНаЭтап(self,id,stage):
        d=self.получитьСделку(id); self._edit(d)
        if d.текущийЭтап in STAGES[3:] or stage not in STAGES or (stage not in STAGES[3:] and STAGES.index(stage)!=STAGES.index(d.текущийЭтап)+1): raise ValueError('Недопустимый переход.')
        if stage in STAGES[3:]:
            self.закрытьСделку(d,stage)
            self.записатьИсторию(id,'Этап: '+stage)
            self.записатьИсторию(id,'Сделка закрыта победой (Этап 4). Показатели учтены в отчете' if stage=='Победа' else 'Сделка закрыта (Отказ)')
            self.analytics.обновитьПоказатели(d)
            return None
        self.изменитьЭтап(d,stage)
        self.записатьИсторию(id,'Этап: '+stage)
        self.tasks.repo.отменить(id)
        step=self._step(stage)
        срок=self.tasks.рассчитатьСрок(step)
        return self.tasks.создатьНапоминание(id,step,срок)
    def добавитьЗаметку(self,id,comment):
        d=self.получитьСделку(id); self._edit(d)
        if not comment.strip(): raise ValueError('Введите комментарий.')
        self.записатьИсторию(id,comment)
