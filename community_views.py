"""Community discovery over modeled directory relationship pairs."""
from collections import Counter, defaultdict
import math
import networkx as nx
from visual_modes import make_elements

PALETTE=['#397dcc','#885bbf','#168e89','#d58a35','#b94f7b','#64748b','#4f8c54','#876dca']

def communities(data, domain='ALL'):
    # Ignore direction only for grouping; preserve original directed records for review.
    graph=data['graph']
    nodes=sorted(n for n in graph if domain=='ALL' or data['objects'][n]['domain'].upper()==domain.upper())
    g=nx.Graph();g.add_nodes_from(nodes)
    g.add_edges_from(sorted((a,b) for a,b in graph.edges if a in g and b in g and a!=b))
    groups=nx.community.louvain_communities(g,seed=42) if g.number_of_edges() else [{n} for n in nodes]
    groups=sorted((sorted(c) for c in groups), key=lambda c:(-len(c),c[0]))
    membership={node:i for i,c in enumerate(groups) for node in c}
    cross=Counter(); bridges=defaultdict(set)
    for a,b in graph.edges:
        if a in membership and b in membership and membership[a]!=membership[b]:
            x,y=membership[a],membership[b]
            cross[x,y]+=1;bridges[a].add(y);bridges[b].add(x)
    return groups,membership,cross,bridges,g

def overview(data, domain='ALL'):
    groups,member,cross,bridges,g=communities(data,domain)
    displayed=list(range(min(24,len(groups))))
    elements=[]
    for i in displayed:
        counts=Counter(data['objects'][n]['type'] for n in groups[i])
        elements.append({'data':{'id':str(i),'label':f'C{i+1} · {len(groups[i])}',
            'color':PALETTE[i%len(PALETTE)],'size':min(95,32+math.sqrt(len(groups[i]))*4),
            'detail':', '.join(f'{v} {k}' for k,v in sorted(counts.items()))}})
    for (a,b),count in sorted(cross.items()):
        if a in displayed and b in displayed:
            elements.append({'data':{'id':f'c{a}-{b}','source':str(a),'target':str(b),'label':str(count),'weight':min(9,1+math.log2(count+1))}})
    options=[{'label':f'Community {i+1} · {len(c)} objects','value':str(i)} for i,c in enumerate(groups)]
    caption=f'{len(groups)} communities · {len(member)} objects · {len(bridges)} cross-community connectors · showing {len(displayed)} largest communities; all available in selector'
    return elements,options,caption

def extract(data,domain,selected,hops=0,focus=None):
    groups,member,cross,bridges,g=communities(data,domain)
    if selected is None or not str(selected).isdigit() or int(selected)>=len(groups):return [],[],[], 'Choose a community.'
    i=int(selected); core=set(groups[i])
    # Rank core members by connecting role and degree; cap display, never summary.
    ranked=sorted(core,key=lambda n:(-len(bridges.get(n,())), -g.degree(n),n))
    chosen=ranked[:60];seen=set(chosen);frontier=set(chosen)
    if focus in core:
        chosen=[focus]+[n for n in chosen if n!=focus];chosen=chosen[:60];seen=set(chosen);frontier={focus}
    for _ in range(int(hops or 0)):
        candidates={v for u in frontier for v in g.neighbors(u) if v not in seen and v not in core}
        frontier=set(sorted(candidates,key=lambda n:(-g.degree(n),n))[:max(0,80-len(chosen))])
        chosen.extend(sorted(frontier));seen.update(frontier)
    records=defaultdict(list)
    for e in data['edges']:
        a,b=e['source'],e['target']
        if a in seen and b in seen and data['graph'].has_edge(a,b):records[a,b].append(e)
    # Keep cross-community connections and a spanning forest before filling the edge budget.
    backbone=nx.Graph();backbone.add_nodes_from(chosen);backbone.add_edges_from(records)
    required=set()
    for a,b in nx.minimum_spanning_edges(backbone,data=False):
        required.add((a,b) if (a,b) in records else (b,a))
    pairs=sorted(records,key=lambda p:(p not in required,member[p[0]]==member[p[1]],p))[:180]
    elements=make_elements(chosen,[(a,b,records[a,b][0]['relation']) for a,b in pairs],data['objects'],labelled_nodes=set(chosen[:18]),edge_records=records)
    for e in elements:
        d=e['data']
        if 'source' not in d:
            n=d['id'];d.update(color=PALETTE[member[n]%len(PALETTE)],community=member[n]+1,connector=len(bridges.get(n,())))
        else:d['cross']=int(member[d['source']]!=member[d['target']])
    stats=Counter(data['objects'][n]['type'] for n in core)
    users=[{'label':data['objects'][n]['name'],'value':n} for n in ranked if data['objects'][n]['type']=='User']
    connector_rows=[(data['objects'][n]['name'],len(bridges[n]),g.degree(n)) for n in ranked if n in bridges]
    caption=f'Community {i+1}: {len(core)} members ({", ".join(f"{v} {k}" for k,v in sorted(stats.items()))}); {len(connector_rows)} connectors. Showing {len(chosen)} objects and {len(pairs)} directed pairs.'
    return elements,users,connector_rows,caption
