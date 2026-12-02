import sqlite3
from models import *
class Database:
    def __init__(self,path):
        self.db=sqlite3.connect(path); self.db.row_factory=sqlite3.Row
        self.db.execute('PRAGMA foreign_keys=ON')
        self.db.executescript('''CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT, role TEXT, login TEXT UNIQUE, password TEXT);
CREATE TABLE IF NOT EXISTS clients(id INTEGER PRIMARY KEY, company TEXT, contact TEXT, phone TEXT, email TEXT, source TEXT);
CREATE TABLE IF NOT EXISTS deals(id INTEGER PRIMARY KEY, title TEXT, stage TEXT, amount TEXT, created TEXT, client INTEGER REFERENCES clients(id), manager INTEGER REFERENCES users(id), note TEXT);
CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY, description TEXT, due TEXT, status TEXT, priority TEXT, deal INTEGER REFERENCES deals(id));
CREATE TABLE IF NOT EXISTS history(id INTEGER PRIMARY KEY, deal INTEGER REFERENCES deals(id), date TEXT, employee INTEGER REFERENCES users(id), comment TEXT);
CREATE TABLE IF NOT EXISTS reports(id INTEGER PRIMARY KEY, type TEXT, period TEXT, date TEXT, data TEXT);
CREATE TABLE IF NOT EXISTS settings(kind TEXT, value TEXT, UNIQUE(kind,value));''')
    def rows(self,sql,args=()): return self.db.execute(sql,args).fetchall()
    def write(self,sql,args=()):
        with self.db: return self.db.execute(sql,args).lastrowid
class РепозиторийСотрудников:
    def __init__(self,db): self.db=db
    def найтиПоЛогину(self,login):
        r=self.db.rows('SELECT * FROM users WHERE login=?',(login,)); return Сотрудник(*r[0]) if r else None
    def сохранить(self,name,role,login,password): return self.db.write('INSERT INTO users(name,role,login,password) VALUES(?,?,?,?)',(name,role,login,password))
    def все(self): return [Сотрудник(*r) for r in self.db.rows('SELECT * FROM users')]
class РепозиторийКлиентов:
    def __init__(self,db): self.db=db
    def найтиПоId(self,id):
        r=self.db.rows('SELECT * FROM clients WHERE id=?',(id,)); return Клиент(*r[0]) if r else None
    def сохранить(self,*v): return self.db.write('INSERT INTO clients(company,contact,phone,email,source) VALUES(?,?,?,?,?)',v)
    def все(self): return [Клиент(*r) for r in self.db.rows('SELECT * FROM clients')]
class РепозиторийСделок:
    def __init__(self,db): self.db=db
    def _model(self,r): return Сделка(r[0],r[1],r[2],Decimal(r[3]),*tuple(r)[4:])
    def найтиПоНомеру(self,id):
        r=self.db.rows('SELECT * FROM deals WHERE id=?',(id,)); return self._model(r[0]) if r else None
    def сохранить(self,*v): return self.db.write('INSERT INTO deals(title,stage,amount,created,client,manager,note) VALUES(?,?,?,?,?,?,?)',v)
    def обновить(self,id,stage): self.db.write('UPDATE deals SET stage=? WHERE id=?',(stage,id))
    def все(self): return [self._model(r) for r in self.db.rows('SELECT * FROM deals')]
class РепозиторийЗадач:
    def __init__(self,db): self.db=db
    def сохранить(self,*v): return self.db.write('INSERT INTO tasks(description,due,status,priority,deal) VALUES(?,?,?,?,?)',v)
    def получитьПоСделке(self,id): return [Задача(*r) for r in self.db.rows('SELECT * FROM tasks WHERE deal=? ORDER BY id DESC',(id,))]
    def завершить(self,id): self.db.write("UPDATE tasks SET status='Выполнена' WHERE id=?",(id,))
    def завершитьПоСделке(self,id): self.db.write("UPDATE tasks SET status='Выполнена' WHERE deal=? AND status='Открыта'",(id,))
    def отменить(self,id): self.db.write("UPDATE tasks SET status='Отменена' WHERE deal=? AND status='Открыта'",(id,))
class РепозиторийОтчетов:
    def __init__(self,db): self.db=db
    def сохранить(self,*v): return self.db.write('INSERT INTO reports(type,period,date,data) VALUES(?,?,?,?)',v)
class РепозиторийИстории:
    def __init__(self,db): self.db=db
    def сохранить(self,*v): return self.db.write('INSERT INTO history(deal,date,employee,comment) VALUES(?,?,?,?)',v)
    def получить(self,id): return [ЗаписьИстории(*r) for r in self.db.rows('SELECT * FROM history WHERE deal=? ORDER BY id DESC',(id,))]
