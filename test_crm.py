import unittest
from app import AppContainer
from services import STAGES,ROLES
class CRMTests(unittest.TestCase):
    def setUp(self):
        self.a=AppContainer(':memory:'); self.a.seed(); self.a.auth.войти('frolov_sales@crm.by','Crm2026!')
    def tearDown(self): self.a.db.db.close()
    def test_login(self):
        with self.assertRaises(ValueError): self.a.auth.войти('frolov_sales@crm.by','bad')
        self.assertFalse(self.a.auth.проверитьДоступ(self.a.auth.user,'reports'))
    def test_client(self):
        with self.assertRaises(ValueError): self.a.client_service.создатьКарточкуКлиента('','','','','')
        i=self.a.client_service.создатьКарточкуКлиента('Компания','Иван','123','','Сайт'); self.assertEqual(self.a.clients.найтиПоId(i).названиеКомпании,'Компания')
    def test_transitions(self):
        s=self.a.deal_service; d=self.a.deals.все()[0]; i=d.id
        with self.assertRaises(ValueError): s.перевестиНаЭтап(i,STAGES[2])
        for stage in STAGES[1:3]:
            s.перевестиНаЭтап(i,stage); self.assertEqual(self.a.deals.найтиПоНомеру(i).текущийЭтап,stage); self.assertEqual(sum(t.статус=='Открыта' for t in self.a.tasks.получитьПоСделке(i)),1)
        s.перевестиНаЭтап(i,'Победа'); self.assertEqual(self.a.deals.найтиПоНомеру(i).текущийЭтап,'Победа'); self.assertEqual(sum(t.статус=='Открыта' for t in self.a.tasks.получитьПоСделке(i)),0)
        with self.assertRaises(ValueError): s.перевестиНаЭтап(i,'Отказ')
        self.assertEqual(self.a.analytics.показатели()['revenue'],'365000')
    def test_final_stage_records_history(self):
        i=self.a.deals.все()[0].id; self.a.deal_service.перевестиНаЭтап(i,'Победа')
        comments=[h.комментарий for h in self.a.history.получить(i)]
        self.assertIn('Этап: Победа',comments)
        self.assertTrue(any(c.startswith('Сделка закрыта победой') for c in comments))
    def test_rejection(self):
        i=self.a.deals.все()[0].id; self.a.deal_service.перевестиНаЭтап(i,'Отказ'); self.assertFalse(any(t.статус=='Открыта' for t in self.a.tasks.получитьПоСделке(i)))
    def test_permissions(self):
        self.a.auth.войти('petrov@crm.by','Crm2026!')
        with self.assertRaises(ValueError): self.a.deal_service.перевестиНаЭтап(1,'Победа')
        self.a.auth.войти('admin@crm.by','Crm2026!')
        with self.assertRaises(ValueError): self.a.deal_service.получитьСделку(1)
    def test_history(self):
        self.a.deal_service.добавитьЗаметку(1,'Звонок'); self.assertEqual(self.a.history.получить(1)[0].комментарий,'Звонок')
    def test_report(self):
        self.a.auth.войти('head@crm.by','Crm2026!'); self.assertTrue(self.a.auth.проверитьДоступ(self.a.auth.user,'reports')); self.assertEqual(self.a.analytics.сформироватьОтчет().данные['won'],1)
if __name__=='__main__': unittest.main()
