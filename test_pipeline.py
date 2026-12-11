import csv, json, sqlite3, tempfile, unittest
from datetime import date
from pathlib import Path
from src.generate import events
from src.pipeline import ROOT, run, detect, distinct, normalize, read_csv

class PipelineTests(unittest.TestCase):
    def test_deterministic_events(self):
        self.assertEqual(events(), events()); self.assertEqual(len(events()), 250)
    def test_expected_detection(self):
        self.assertEqual({a['rule'] for a in detect(events())}, {'FAILED_LOGIN_BURST','SUCCESS_AFTER_FAILURES','PRIVILEGE_CHANGE','BACKUP_FAILURE'})
        self.assertEqual(len(detect(events())),4)
    def test_no_false_burst_on_normal_logins(self):
        self.assertEqual(detect(events()[:240]),[])
    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError): distinct([{'id':'a'},{'id':'a'}],'id')
    def test_rolling_window_across_clock_boundary(self):
        rows=[]
        for i,t in enumerate(['10:58','10:59','11:00','11:01','11:02']):
            rows.append({'asset_id':'A01','user_id':'u','event_type':'login','outcome':'failure','timestamp_utc':f'2026-12-10T{t}:00+00:00'})
        self.assertEqual(detect(rows)[0]['rule'],'FAILED_LOGIN_BURST')
    def test_bad_asset_reference_rejected(self):
        paths=ROOT/'data'
        c=read_csv(paths/'public/wa_commodity_sales.csv'); k=read_csv(paths/'public/kev_sample.csv'); a=read_csv(paths/'lab/assets.csv'); f=read_csv(paths/'lab/findings.csv')
        f[0]['asset_id']='bad'
        with self.assertRaises(ValueError): normalize(c,k,a,f,events(),date(2026,12,11))
    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp); m=run(ROOT,p)
            self.assertEqual((m['open_findings'],m['high_priority'],m['synthetic_alerts']),(5,3,4))
            with sqlite3.connect(p/'analytics.sqlite') as db:
                self.assertEqual(db.execute('select count(*) from risk_queue where finding_id="F05"').fetchone()[0],0)
                self.assertEqual(db.execute('select count(*) from risk_queue where kev_match="Listed"').fetchone()[0],5)
            self.assertTrue((p/'dashboard.html').exists()); self.assertEqual(len(json.loads((p/'manifest.json').read_text())['inputs']),4)
    def test_missing_cve_not_equated_to_safe(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp); k=p/'kev.csv'; rows=read_csv(ROOT/'data/public/kev_sample.csv')
            with k.open('w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows([r for r in rows if r['cveID']!='CVE-2026-52910'])
            run(ROOT,p/'out',k)
            with sqlite3.connect(p/'out/analytics.sqlite') as db:
                self.assertEqual(db.execute("select count(*) from risk_queue where kev_match='Not in loaded catalog'").fetchone()[0],2)
if __name__=='__main__': unittest.main()
