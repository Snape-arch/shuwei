"""Deterministic CP-SAT comparator using only public predictive durations."""
from q3_world import *
sys.path.insert(0,str(BASE/'vendor'))
from ortools.sat.python import cp_model
import time

def plan_cp(J,view,means,reserves,H,B,limit=.02):
    n=len(J);m=cp_model.CpModel();scale=100;cs=10000
    t=int(np.ceil(view.time*scale-1e-8));Hn=int(H*scale);rem=int(np.floor((B-view.cost)*cs+1e-7));active=[i for i in range(n) if not view.attempted&(1<<i)]
    if not active:return [],{},dict(status='EMPTY',gap=0.,seconds=0.,bound=0.)
    y={i:m.new_bool_var(f'y{i}') for i in active};on={i:m.new_bool_var(f'o{i}') for i in active};start={i:m.new_int_var(0,Hn,f's{i}') for i in active};end={i:m.new_int_var(0,Hn,f'c{i}') for i in active};avail={i:m.new_int_var(0,Hn,f'a{i}') for i in active};arcs=[];flow={};cost=[]
    empty=m.new_bool_var('empty');arcs.append((0,0,empty));m.add(sum(y.values())==0).only_enforce_if(empty);m.add(sum(y.values())>=1).only_enforce_if(empty.Not())
    node={i:k+1 for k,i in enumerate(active)}
    for i in active:
        p=int(np.ceil(means[i]*scale-1e-8));b=float(reserves[i]);ab=int(np.ceil(max(means[i],b)*scale-1e-8));m.add(end[i]==start[i]+p).only_enforce_if(y[i]);m.add(avail[i]==start[i]+ab).only_enforce_if(y[i]);m.add(start[i]==0).only_enforce_if(y[i].Not());m.add(end[i]==0).only_enforce_if(y[i].Not());m.add(avail[i]==0).only_enforce_if(y[i].Not());m.add(on[i]<=y[i]);m.add(end[i]<=int(np.floor(J[i,1]*scale+1e-8))).only_enforce_if(on[i]);arcs.append((node[i],node[i],y[i].Not()));cost.append(int(np.ceil((2+.1*b)*cs-1e-8))*y[i])
        pred=int(J[i,4])
        for k in range(n):
            if pred&(1<<k):
                if view.done&(1<<k):continue
                if k not in y:m.add(y[i]==0)
                else:m.add(y[i]<=y[k]);m.add(start[i]>=end[k]).only_enforce_if(y[i])
        for prev in [-1]+[k for k in active if k!=i]:
            x=m.new_bool_var(f'x{prev}_{i}');flow[(prev,i)]=x;arcs.append((0 if prev<0 else node[prev],node[i],x));zone=view.zone if prev<0 else int(J[prev,3]);D=float(np.linalg.norm(ZONES[zone]-ZONES[int(J[i,3])]))
            travel=int(np.ceil((D+.5)*scale-1e-8));release=int(np.ceil(J[i,0]*scale-1e-8));m.add(start[i]>=release+travel).only_enforce_if(x)
            m.add(start[i]>=(t if prev<0 else avail[prev])+travel).only_enforce_if(x);cost.append(int(np.ceil(.2*D*cs-1e-8))*x)
        ret=m.new_bool_var(f'return{i}');flow[(i,-1)]=ret;arcs.append((node[i],0,ret))
    m.add_circuit(arcs);totalcost=sum(cost);m.add(totalcost<=max(rem,-1));W=int(J[:,2].sum());endcoef=max(rem,0)+1;donecoef=(len(active)*Hn+1)*endcoef;ontimecoef=(W+1)*donecoef
    m.maximize(ontimecoef*sum(int(J[i,2])*on[i] for i in active)+donecoef*sum(int(J[i,2])*y[i] for i in active)-endcoef*sum(end.values())-totalcost)
    m.add_hint(empty,1)
    for i in active:m.add_hint(y[i],0);m.add_hint(on[i],0);m.add_hint(start[i],0);m.add_hint(end[i],0);m.add_hint(avail[i],0)
    for x in flow.values():m.add_hint(x,0)
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.random_seed=82137;solver.parameters.max_deterministic_time=limit;solver.parameters.max_time_in_seconds=5.
    tic=time.perf_counter();status=solver.solve(m);secs=time.perf_counter()-tic;feasible=status in [cp_model.OPTIMAL,cp_model.FEASIBLE]
    order=[];times={}
    if feasible:
        k=-1
        for _ in active:
            nxt=next((i for i in active if (k,i) in flow and solver.boolean_value(flow[(k,i)])),None)
            if nxt is None:break
            order.append(nxt);times[nxt]=solver.value(start[nxt])/scale;k=nxt
    val=solver.objective_value if feasible else 0.;bound=solver.best_objective_bound if status!=cp_model.MODEL_INVALID else np.nan
    info=dict(status=solver.status_name(status),seconds=secs,gap=float(max(0,bound-val)/max(1,abs(val))) if feasible else np.nan,bound=float(bound),objective=float(val),deterministic_budget=limit)
    return order,times,info
