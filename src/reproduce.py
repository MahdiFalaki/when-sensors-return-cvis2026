"""Reproduce selected V5.9 results from saved per-trajectory summaries.

Adapted from the project's frozen pooled assessment (2026-11-05). This does
not run trackers, decode response tensors, or reconstruct frame-level inputs.
"""
from __future__ import annotations
import argparse,csv,json,statistics
from collections import Counter,defaultdict
from pathlib import Path

TRACKERS=('sutrack','seatrack','xtrack','uetrack')
CONDITIONS=('CLEAN','RGB_BLACKOUT','THERMAL_BLACKOUT')
COHORTS={'A':24,'E1':16,'RUN75':3,'RUN60':7,'RUN90':9,'RUN6H':21}
GROUPS={'ORIGINAL40_FOUR':{'A','E1'},'EXTENSION40_FOUR':{'RUN75','RUN60','RUN90','RUN6H'}}
def read(path):
    with path.open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))
def require(test,message):
    if not test: raise ValueError(message)
def load(data):
    pop=read(data/'population.csv');runs=read(data/'trajectory_summaries.csv');matched=read(data/'matched_summaries.csv');events=read(data/'recovery_summaries.csv')
    require(len(pop)==80 and len({x['sequence'] for x in pop})==80,'population must contain 80 distinct IDs')
    require(Counter(x['cohort'] for x in pop)==COHORTS,'cohort counts differ')
    require(all(x['group']==('ORIGINAL40' if x['cohort'] in GROUPS['ORIGINAL40_FOUR'] else 'EXTENSION40') for x in pop),'cohort group mismatch')
    require(all(int(x['S'])==int(x['N'])//3 and int(x['R'])==int(x['S'])+20 and int(x['restored_frames_per_trajectory'])==100 for x in pop),'protocol timing mismatch')
    keys={(x['cohort'],x['sequence'],x['tracker'],x['condition']) for x in runs}
    expected={(x['cohort'],x['sequence'],t,c) for x in pop for t in TRACKERS for c in CONDITIONS}
    require(len(runs)==960 and keys==expected and len({x['run_id'] for x in runs})==960,'trajectory panel incomplete or duplicated')
    require(all(int(x['frames'])==100 and sum(int(x['case_'+c]) for c in 'ABC')==int(x['native_BAD']) for x in runs),'trajectory count invariant failed')
    byid={r['run_id']:r for r in runs}
    outages={r['run_id'] for r in runs if r['condition']!='CLEAN'}
    require(len(matched)==640 and {r['run_id'] for r in matched}==outages,'paired rows incomplete')
    require(len(events)==640 and {r['run_id'] for r in events}==outages,'recovery rows incomplete')
    for row in matched:
        r=byid[row['run_id']];c=byid.get(row['clean_id'])
        require(c is not None and c['condition']=='CLEAN' and all(c[k]==r[k]==row[k] for k in ['cohort','sequence','tracker']) and r['condition']==row['condition'],'bad CLEAN pairing')
    return pop,runs,matched,events

def build_table(pop,runs,matched):
    output=[]
    for scope,cohorts in GROUPS.items():
        for tracker in TRACKERS:
            rr=[x for x in runs if x['cohort'] in cohorts and x['tracker']==tracker and x['condition']!='CLEAN']
            mm=[x for x in matched if x['cohort'] in cohorts and x['tracker']==tracker]
            numer=sum(int(x['full_C_gain_all_BAD']) for x in rr);denom=sum(int(x['full_C_gain']) for x in rr)
            videos=defaultdict(lambda:[0,0])
            for x in rr:
                v=videos[x['sequence']];v[0]+=int(x['full_C_gain_all_BAD']);v[1]+=int(x['full_C_gain'])
            ratios=[n/d for n,d in videos.values() if d]
            row={'scope':scope,'tracker':tracker,'videos':len(videos),'RGB_native_q_loss':statistics.mean(float(x['native_q_loss']) for x in mm if x['condition']=='RGB_BLACKOUT'),'thermal_native_q_loss':statistics.mean(float(x['native_q_loss']) for x in mm if x['condition']=='THERMAL_BLACKOUT'),'central_all_BAD_frames':numer,'central_qualifying_frames':denom,'central_frame_weighted_fraction':numer/denom,'central_equal_contributor_video_mean':statistics.mean(ratios),'central_positive_videos':sum(n>0 for n,d in videos.values()),'central_contributing_videos':len(ratios)}
            output.append(row)
    return output

def build_findings(pop,runs,matched,events):
    outage=[r for r in runs if r['condition']!='CLEAN'];clean=[r for r in runs if r['condition']=='CLEAN'];prim=[x for x in events if int(x['primary_recovery_cohort'])];recovered=[x for x in prim if int(x['recovered'])]
    av=defaultdict(list)
    for r in outage:av[r['sequence']].append(r)
    case_video=[]
    for rows in av.values():
        n=sum(int(x['case_C']) for x in rows);d=sum(int(x['native_BAD']) for x in rows)
        if d:case_video.append(n/d)
    central=lambda rows:(sum(int(x['full_C_gain_all_BAD']) for x in rows),sum(int(x['full_C_gain']) for x in rows))
    n=sum(int(x['native_BAD']) for x in outage);abc={c:sum(int(x['case_'+c]) for x in outage) for c in 'ABC'}
    mby=defaultdict(list)
    for r in matched:mby[(r['sequence'],r['condition'])].append(float(r['native_q_loss']))
    return {'outage_frames':sum(int(x['frames']) for x in outage),'native_failed':n,'case_A':abc['A'],'case_B':abc['B'],'case_C':abc['C'],'adequate_candidate_videos':len({x['sequence'] for x in outage if int(x['case_A'])+int(x['case_B'])}),'failed_contributing_videos':len(case_video),'case_C_equal_video_mean':statistics.mean(case_video),'central_original':central([x for x in outage if x['cohort'] in GROUPS['ORIGINAL40_FOUR']]),'central_extension':central([x for x in outage if x['cohort'] in GROUPS['EXTENSION40_FOUR']]),'central_clean':central(clean),'rgb_candidate_lost':sum(int(x['candidate_lost']) for x in matched if x['condition']=='RGB_BLACKOUT'),'rgb_candidate_gained':sum(int(x['candidate_gained']) for x in matched if x['condition']=='RGB_BLACKOUT'),'video_quality_worse_rgb':sum(statistics.mean(v)>1e-12 for (s,c),v in mby.items() if c=='RGB_BLACKOUT'),'video_quality_worse_thermal':sum(statistics.mean(v)>1e-12 for (s,c),v in mby.items() if c=='THERMAL_BLACKOUT'),'primary':len(prim),'primary_videos':len({x['sequence'] for x in prim}),'recovered':len(recovered),'censored':len(prim)-len(recovered),'later_relapse':sum(int(x['later_relapse']) for x in recovered),'relapse_videos':len({x['sequence'] for x in recovered if int(x['later_relapse'])}),'terminal_five_failed':sum(int(x['terminal_five_BAD']) for x in prim),'clean_terminal_five_failed':sum(int(x['clean_terminal_five_BAD']) for x in prim)}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--data-dir',type=Path,default=Path(__file__).resolve().parents[1]/'data');p.add_argument('--output-dir',type=Path,required=True);a=p.parse_args()
    pop,runs,matched,events=load(a.data_dir);table=build_table(pop,runs,matched);findings=build_findings(pop,runs,matched,events)
    a.output_dir.mkdir(parents=True,exist_ok=True)
    with (a.output_dir/'table1.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(table[0]),lineterminator='\n');w.writeheader();w.writerows(table)
    (a.output_dir/'findings.json').write_text(json.dumps(findings,indent=2)+'\n',encoding='utf-8');print('Wrote table1.csv and findings.json to',a.output_dir)
if __name__=='__main__':main()
