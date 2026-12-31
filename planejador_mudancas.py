#!/usr/bin/env python3
"""Avaliação didática offline de registros fictícios de mudança de TI."""
from __future__ import annotations
import argparse
from datetime import datetime
import json
from pathlib import Path
import sys

IMPACT_POINTS={"baixo":1,"medio":2,"alto":3}
BLAST_POINTS={"local":1,"equipe":2,"organizacao":3}
REQUIRED_PREREQUISITES={"responsavel","aprovacao","plano_de_teste","plano_de_retorno","backup_validado"}


def validate_timestamp(value, field):
    if not isinstance(value,str): raise ValueError(f"{field}: esperado ISO 8601 com fuso")
    try: dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    except ValueError as e: raise ValueError(f"{field}: data/hora inválida") from e
    if dt.tzinfo is None or dt.utcoffset() is None: raise ValueError(f"{field}: fuso explícito obrigatório")
    return dt


def evaluate(data):
    if not isinstance(data,dict): raise ValueError("A raiz do JSON deve ser um objeto")
    required=("change_id","title","planned_start","planned_end","impact","complexity","blast_radius","rollback_documented","monitoring_ready","tested","prerequisites")
    missing=[k for k in required if k not in data]
    if missing: raise ValueError("Campos ausentes: "+", ".join(missing))
    for k in ("change_id","title"):
        if not isinstance(data[k],str) or not data[k].strip(): raise ValueError(f"{k} deve ser texto não vazio")
    start=validate_timestamp(data["planned_start"],"planned_start")
    end=validate_timestamp(data["planned_end"],"planned_end")
    if end <= start: raise ValueError("planned_end deve ser posterior a planned_start")
    if not isinstance(data["impact"],str) or data["impact"] not in IMPACT_POINTS: raise ValueError("impact deve ser baixo, medio ou alto")
    if not isinstance(data["blast_radius"],str) or data["blast_radius"] not in BLAST_POINTS: raise ValueError("blast_radius deve ser local, equipe ou organizacao")
    if isinstance(data["complexity"],bool) or not isinstance(data["complexity"],int) or data["complexity"] not in (1,2,3): raise ValueError("complexity deve ser 1, 2 ou 3")
    for k in ("rollback_documented","monitoring_ready","tested"):
        if not isinstance(data[k],bool): raise ValueError(f"{k} deve ser booleano")
    prereqs=data["prerequisites"]
    if not isinstance(prereqs,list): raise ValueError("prerequisites deve ser lista")
    done=set()
    for i,item in enumerate(prereqs):
        if not isinstance(item,dict) or not isinstance(item.get("name"),str) or not item["name"].strip() or not isinstance(item.get("done"),bool):
            raise ValueError(f"prerequisites[{i}] requer name não vazio e done booleano")
        if item["done"]: done.add(item["name"])
    absent=sorted(REQUIRED_PREREQUISITES-done)
    factors=[
        {"name":"impacto", "points":IMPACT_POINTS[data["impact"]], "reason":data["impact"]},
        {"name":"complexidade", "points":data["complexity"], "reason":str(data["complexity"])},
        {"name":"abrangencia", "points":BLAST_POINTS[data["blast_radius"]], "reason":data["blast_radius"]},
        {"name":"retorno documentado", "points":0 if data["rollback_documented"] else 2, "reason":"sim" if data["rollback_documented"] else "não (+2)"},
        {"name":"monitoramento pronto", "points":0 if data["monitoring_ready"] else 1, "reason":"sim" if data["monitoring_ready"] else "não (+1)"},
        {"name":"teste executado", "points":0 if data["tested"] else 2, "reason":"sim" if data["tested"] else "não (+2)"},
    ]
    score=sum(x["points"] for x in factors)
    risk="baixo" if score <= 6 else "medio" if score <= 10 else "alto"
    if absent: recommendation="bloquear: pré-requisitos pendentes"
    elif risk=="alto": recommendation="revisão adicional: risco alto"
    else: recommendation="apta para avaliação humana; não é autorização"
    return {"change_id":data["change_id"].strip(),"title":data["title"].strip(),"planned_start":start.isoformat(),"planned_end":end.isoformat(),"risk_score":score,"risk_level":risk,"factors":factors,"missing_prerequisites":absent,"recommendation":recommendation,"decision_note":"Avaliação didática; isso não constitui autorização. A decisão cabe às pessoas responsáveis."}


def render(report):
    out=[f"Mudança: {report['change_id']} — {report['title']}",f"Risco: {report['risk_level']} (pontuação {report['risk_score']})","Fatores:"]
    out += [f"- {f['name']}: +{f['points']} ({f['reason']})" for f in report['factors']]
    out.append("Pré-requisitos pendentes: "+(", ".join(report['missing_prerequisites']) if report['missing_prerequisites'] else "nenhum"))
    out += [f"Recomendação: {report['recommendation']}",report['decision_note']]
    return "\n".join(out)


def main(argv=None):
    parser=argparse.ArgumentParser(description="Avalia didaticamente JSON fictício; não executa mudanças.")
    parser.add_argument("arquivo",type=Path,help="registro JSON")
    parser.add_argument("--json",action="store_true",help="imprime relatório em JSON")
    args=parser.parse_args(argv)
    try:
        data=json.loads(args.arquivo.read_text(encoding="utf-8")); report=evaluate(data)
    except (OSError,json.JSONDecodeError,ValueError) as exc:
        print(f"Erro: {exc}",file=sys.stderr); return 2
    print(json.dumps(report,ensure_ascii=False,indent=2) if args.json else render(report))
    return 0

if __name__=="__main__": raise SystemExit(main())
