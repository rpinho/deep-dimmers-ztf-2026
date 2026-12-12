#!/bin/zsh
# Run the chain on every |b|>=10 star whose object ids are all fetched (complete stars).
set -e
cd "$(dirname $0)/.."
PY=.venv/bin/python
$PY scripts/stageB_assemble.py _work/rgplan_all.csv data/stageB_targets.csv _work/stageB_interim.csv
$PY -c "
import pandas as pd; d=pd.read_csv('_work/stageB_interim.csv',low_memory=False); d=d[(d.fetched_all_oids==True)&(d.b.abs()>=10)]; d.to_csv('_work/stageB_hib_done.csv',index=False); print('hib evaluated',len(d))"
$PY scripts/pass2_magerr.py _work/stageB_hib_done.csv data/stageB_targets.csv _work/pass2.csv
$PY -c "
import pandas as pd; p=pd.read_csv('_work/pass2.csv'); d=pd.read_csv('_work/stageB_hib_done.csv',low_memory=False)
s=d[d.star_id.isin(p[p.pass_stageB_relaxed_p2].star_id) | (d.pass_stageB==True)][['star_id','ra','dec']]; s.to_csv('_work/survivors_B.csv',index=False); print('Stage B survivors',len(s))"
$PY scripts/periodicity.py _work/survivors_B.csv _work/surv_periodicity.csv > /dev/null
$PY scripts/gaia_match.py _work/survivors_B.csv _work/surv_gaia.csv > /dev/null
$PY scripts/stageC_catalogs.py _work/survivors_B.csv _work/surv_catalogs.csv > _work/stageC.log 2>&1
$PY scripts/vet_asassn_v3.py _work/survivors_B.csv _work/surv_asassn.csv > /dev/null
$PY scripts/wise_colors.py _work/survivors_B.csv _work/surv_wise.csv
$PY scripts/simbad_refs.py _work/survivors_B.csv _work/surv_simbad.csv
echo DOWNSTREAM_DONE
