from pathlib import Path
import subprocess
import sys
import unittest
from planejador_mudancas import evaluate


class PlannerTests(unittest.TestCase):
    def base(self):
        return {"change_id":"X1","title":"Mudança de teste","planned_start":"2026-02-10T22:00:00-03:00","planned_end":"2026-02-10T23:00:00-03:00","impact":"baixo","complexity":1,"blast_radius":"local","rollback_documented":True,"monitoring_ready":True,"tested":True,"prerequisites":[{"name":x,"done":True} for x in ["responsavel","aprovacao","plano_de_teste","plano_de_retorno","backup_validado"]]}

    def test_valida_risco_baixo(self):
        r=evaluate(self.base())
        self.assertEqual(r["risk_score"],3); self.assertEqual(r["risk_level"],"baixo")
        self.assertIn("não constitui autorização",r["decision_note"])

    def test_risco_alto_por_fatores(self):
        d=self.base(); d.update(impact="alto",complexity=3,blast_radius="organizacao",rollback_documented=False,monitoring_ready=False,tested=False)
        self.assertEqual(evaluate(d)["risk_level"],"alto")

    def test_pre_requisito_pendente_bloqueia(self):
        d=self.base(); d["prerequisites"][0]["done"]=False
        r=evaluate(d)
        self.assertEqual(r["missing_prerequisites"],["responsavel"])
        self.assertTrue(r["recommendation"].startswith("bloquear"))

    def test_campo_invalido_e_fuso(self):
        for key,value in [("impact","critico"),("complexity",4),("planned_start","2026-02-10T22:00:00"),("tested","sim")]:
            d=self.base(); d[key]=value
            with self.assertRaises(ValueError): evaluate(d)

    def test_intervalo_temporal_invertido(self):
        d=self.base(); d["planned_end"]=d["planned_start"]
        with self.assertRaises(ValueError): evaluate(d)

    def test_prerequisito_malformado(self):
        d=self.base(); d["prerequisites"]=[{"name":"aprovacao","done":"sim"}]
        with self.assertRaises(ValueError): evaluate(d)

    def test_cli_sucesso_e_erro(self):
        root=Path(__file__).resolve().parents[1]
        ok=subprocess.run([sys.executable,str(root/"planejador_mudancas.py"),str(root/"exemplo.json"),"--json"],capture_output=True,text=True)
        self.assertEqual(ok.returncode,0,ok.stderr)
        self.assertIn('"risk_level": "medio"',ok.stdout)
        self.assertIn('"backup_validado"',ok.stdout)
        invalid=subprocess.run([sys.executable,str(root/"planejador_mudancas.py"),str(root/"tests"/"entrada_invalida.json")],capture_output=True,text=True)
        self.assertEqual(invalid.returncode,2)
        bad=subprocess.run([sys.executable,str(root/"planejador_mudancas.py"),str(root/"nao-existe.json")],capture_output=True,text=True)
        self.assertEqual(bad.returncode,2)

if __name__=="__main__": unittest.main()
