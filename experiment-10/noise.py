"""Post-hoc exact reassignment test, conditional on the observed successes."""
from math import comb, prod
import json
from evaluate import HERE


def probability(total):
    # Allocate four of the pooled eight successes/failures to the first agent.
    return sum(comb(total,k)*comb(8-total,4-k) for k in range(5)
               if min(k,total-k)<=1 and max(k,total-k)>=3)/comb(8,4)


def distribution(ps):
    mass = [1.]
    for p in ps:
        mass = [x*(1-p)+y*p for x,y in zip(mass+[0], [0]+mass)]
    return mass


if __name__ == '__main__':
    r = json.loads((HERE/'results.json').read_text())
    ps=[]
    for a,b in zip(r['q8']['by_case'],r['g8']['by_case']):
        ps.append(1-prod(1-probability(i+j) for i,j in zip(a['correct'],b['correct'])))
    fair = 1-(1-2*(5/16)**2)**4
    assert probability(0)==probability(8)==0 and probability(4)==34/70
    print('Fair coins, expected number and chance of passing',20*fair,sum(distribution([fair]*20)[8:]))
    print('Pooled null, expected number and chance of passing',sum(ps),sum(distribution(ps)[8:]))
    print('Pooled null probability at least as many as observed',sum(distribution(ps)[len(r['discordant']):]))
