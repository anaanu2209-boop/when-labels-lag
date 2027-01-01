import unittest
import math
from lab import COUNTS,DAYS,run,paired_blocks,replay,radius,METHODS
from server import app,ROUTES

class TestLab(unittest.TestCase):
    def test_data(self):
        self.assertEqual(len(set(DAYS)),731)
        self.assertEqual(sum(COUNTS),3292679)
        self.assertEqual(DAYS[365],'2012-01-01')
    def test_delay(self):
        for model in ('ridge','weekly'):
            p = dict(model=model,target=90,window=90,delay=6,gain=2)
            # Change the first unobservable label at forecast day 400 and all subsequent values.
            for a,b in zip(replay(COUNTS,**p),replay(COUNTS[:394]+(999999,)*337,**p)):
                if a['date']>DAYS[400]: break
                for k in ('prediction','adaptive_lo','adaptive_hi','rolling_hi','frozen_hi'):
                    self.assertEqual(a[k],b[k])
    def test_forecasts(self):
        self.assertEqual(radius([1,3,2,4],.4),3)
        self.assertEqual(paired_blocks([3]*50),[3,3])
        for q in [(),(('target','95'),('window','45'),('delay','6'),('model','weekly'))]:
            res=run('forecast',q)
            self.assertEqual(len(res['rows']),366)
            for method in METHODS:
                for r in res['rows']:
                    lo,hi=r[method+'_lo'],r[method+'_hi']
                    self.assertTrue(math.isfinite(hi) and 0<=lo<=r['prediction']<=hi)
                    self.assertEqual(lo<=r['observed']<=hi,r[method+'_hit'])
                    self.assertGreaterEqual(r[method+'_score'],hi-lo)
    def test_boundaries(self):
        api = '/api/forecast'
        for route in ROUTES:
            self.assertTrue(route in ('/', '/map') or route.startswith('/forecast/'))
        for path,query,code in [(api,'',200),(api,'unknown=1',400),
                               (api,'model=bad',400),
                               (api,'model=ridge&model=ridge',400),
                               ('/health','',200),('/api/other','',404),
                               ('/other/poc','',404),('/../server.py','',404),
                               ('/app.js','',200),('/style.css','',200)]+[(p,'',200) for p in ROUTES]:
            app(dict(PATH_INFO=path,REQUEST_METHOD='GET',QUERY_STRING=query),
                lambda status,h:self.assertEqual(int(status[:3]),code))
