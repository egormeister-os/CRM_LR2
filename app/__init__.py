from pathlib import Path
import tkinter as tk
from repositories import *
from services import *
from ui import ГлавноеОкно,ОкноАвторизации
class AppContainer:
    def __init__(self,path):
        self.db=Database(path); self.users=РепозиторийСотрудников(self.db); self.clients=РепозиторийКлиентов(self.db); self.deals=РепозиторийСделок(self.db); self.tasks=РепозиторийЗадач(self.db); self.reports=РепозиторийОтчетов(self.db); self.history=РепозиторийИстории(self.db)
        self.auth=СервисАвторизации(self.users); self.client_service=СервисКлиентов(self.clients); self.task_service=СервисЗадач(self.tasks); self.analytics=СервисАналитики(self.deals,self.reports,self.users,self.history); self.deal_service=СервисСделок(self.deals,self.client_service,self.task_service,self.analytics,self.history,self.auth); self.last_login=''
    def seed(self):
        if self.users.все(): return
        for source in ('Входящий звонок','Сайт','Рекомендация','Реклама'): self.db.write('INSERT OR IGNORE INTO settings VALUES(?,?)',('Источник',source))
        for n,l,r in [('Фролов М. А.','frolov_sales@crm.by',ROLES[0]),('Петров В. С.','petrov@crm.by',ROLES[0]),('Руководитель отдела','head@crm.by',ROLES[1]),('Администратор','admin@crm.by',ROLES[2])]: self.auth.зарегистрировать(n,l,'Crm2026!',r)
        u=self.auth.войти('frolov_sales@crm.by','Crm2026!')
        for company,contact,phone,email,title,amount,stage in [('ООО «Вектор»','Петров В. И.','+375 (29) 555-11-22','sales@vektor.by','Внедрение базовой CRM','45000','Контакт'),('ЗАО «БелЭкспорт»','Сидоров А. В.','+375 (29) 111-22-33','info@example.by','Интеграция оборудования','120000','Квалификация'),('ООО «БелИнформ»','Иванов И. И.','+375 (29) 123-45-67','info@belinform.by','Поставка корпоративных лицензий','150000','КП / Договор'),('ОАО «МинскПром»','Орлов В. П.','+375 (29) 222-33-44','office@example.by','Корпоративная система','320000','КП / Договор')]:
            c=self.client_service.создатьКарточкуКлиента(company,contact,phone,email,'Входящий звонок'); id=self.deal_service.создатьСделку(title,c,amount,stage,u.id,'Первичное обращение клиента')
            if company=='ОАО «МинскПром»': self.deal_service.перевестиНаЭтап(id,'Победа')
        petrov=next(x for x in self.users.все() if x.роль==ROLES[0] and x.id!=u.id)
        self.auth.войти('petrov@crm.by','Crm2026!')
        for company,contact,phone,email,title,amount,stage in [('ООО «ГарантСервис»','Козлов Д. Н.','+375 (29) 777-88-99','info@garant.by','Техническое обслуживание','95000','Контакт'),('ЗАО «СтройМир»','Мельник С. С.','+375 (29) 654-32-10','sales@stroimir.by','Поставка оборудования','210000','КП / Договор')]:
            c=self.client_service.создатьКарточкуКлиента(company,contact,phone,email,'Рекомендация'); self.deal_service.создатьСделку(title,c,amount,stage,petrov.id,'Первичное обращение клиента')
        self.auth.войти('frolov_sales@crm.by','Crm2026!')
        self.auth.выйти()
    def create(self,cls,*args): return cls(self,*args)
    def clear(self):
        self.root.unbind('<Return>')
        for w in self.root.winfo_children(): w.destroy()
    def show_login(self): self.clear(); self.current=self.create(ОкноАвторизации)
    def show_main(self): self.clear(); self.current=self.create(ГлавноеОкно)
    def refresh(self): self.current.refresh()
    def logout(self): self.auth.выйти(); self.show_login()
class MainApp:
    @staticmethod
    def main():
        app=AppContainer(Path(__file__).resolve().parent.parent/'crm_database.db'); app.seed(); app.root=tk.Tk(); app.show_login(); app.root.mainloop()
