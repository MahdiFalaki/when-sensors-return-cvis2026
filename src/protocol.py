"""Portable scalar expressions for the frozen diagnostic protocol.

Based on the study's inclusive-XYWH and outage predicates; these helpers are
not tracker adapters and have not been validated against all recorded boxes.
"""
import math

def schedule(length):
    if not isinstance(length,int) or length<=0:raise ValueError('length must be a positive integer')
    start=length//3;restore=start+20
    if restore+100>length:raise ValueError('sequence does not have 100 restored frames')
    return start,restore,restore+100

def blacked_out(condition,frame,start,restore):
    if condition not in ('CLEAN','RGB_BLACKOUT','THERMAL_BLACKOUT'):raise ValueError('invalid condition')
    if frame==0 or not start<=frame<restore or condition=='CLEAN':return None
    return 'rgb' if condition=='RGB_BLACKOUT' else 'thermal'

def _box(b):
    if len(b)!=4 or not all(math.isfinite(float(v)) for v in b) or b[2]<0 or b[3]<0:raise ValueError('expected finite xywh with nonnegative size')
    return tuple(float(v) for v in b)

def overlap_and_error(pred,visible,thermal):
    p=_box(pred)
    def measure(g):
        g=_box(g); x1=max(p[0],g[0]);y1=max(p[1],g[1]);x2=min(p[0]+p[2]-1,g[0]+g[2]-1);y2=min(p[1]+p[3]-1,g[1]+g[3]-1)
        intersection=max(0,x2-x1+1)*max(0,y2-y1+1);union=p[2]*p[3]+g[2]*g[3]-intersection
        error=math.hypot((p[0]+p[2]/2)-(g[0]+g[2]/2),(p[1]+p[3]/2)-(g[1]+g[3]/2))
        return (intersection/union if union>0 else 0.0),error
    a=measure(visible);b=measure(thermal)
    return max(a[0],b[0]),min(a[1],b[1])

def state(q,e):
    if not math.isfinite(q) or not math.isfinite(e):raise ValueError('non-finite metric')
    if q>=0.5 and e<=20:return 'adequate'
    if q<0.2 or e>20:return 'failed'
    return 'intermediate'

def candidate_case(native_state,raw_adequate,any_adequate):
    if native_state!='failed':raise ValueError('case applies only to native failure')
    if raw_adequate and not any_adequate:raise ValueError('raw candidate must be part of candidate set')
    return 'A' if raw_adequate else ('B' if any_adequate else 'C')

def crop_support(target, crop_xyxy, image_shape):
    """Support in the original source image, excluding crop padding.

    Crop bounds are half-open integer image coordinates. A zero-area overlap
    is absent; full containment is geometric and does not establish visibility.
    """
    x,y,w,h=_box(target)
    if w<=0 or h<=0:raise ValueError('target area must be positive')
    l,t,r,b=map(float,crop_xyxy);height,width=map(float,image_shape[:2])
    if not all(math.isfinite(v) for v in (l,t,r,b,height,width)) or r<l or b<t or width<=0 or height<=0:raise ValueError('invalid crop or image shape')
    full=x>=max(0,l) and y>=max(0,t) and x+w<=min(width,r) and y+h<=min(height,b)
    area=max(0,min(x+w,r,width)-max(x,l,0))*max(0,min(y+h,b,height)-max(y,t,0))
    return 'full' if full else ('absent' if area==0 else 'partial')

def episodes(states, first_frame=0):
    """Five failed frames confirm an episode; five adequate frames end it.

    Adapted from the frozen temporal episode loop. Starting mid-episode needs
    earlier state history; absence of an event at a truncated boundary is not
    evidence that the tracker was healthy before that boundary.
    """
    records=[];active=None;bad_count=healthy_count=0
    for i,s in enumerate(states):
        if s not in ('H','I','B'):raise ValueError('states must be H, I or B')
        t=first_frame+i
        if active is None:
            bad_count=bad_count+1 if s=='B' else 0
            if bad_count==5:
                active={'onset':t-4,'confirmation':t,'first_healthy':None,'recovery_confirmation':None};records.append(active);healthy_count=0
        else:
            healthy_count=healthy_count+1 if s=='H' else 0
            if healthy_count==5:
                active['first_healthy']=t-4;active['recovery_confirmation']=t;active=None;bad_count=0
    boundary=first_frame+len(states)-bad_count if active is None and 0<bad_count<5 else None
    return records,boundary
