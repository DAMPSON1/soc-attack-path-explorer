"""Additional visualization modes from the existing BloodHound sample.
Containment is organizational (not an attack path). All other paths are illustrative.
"""
from collections import defaultdict, deque
from pathlib import Path
import zipfile, json, math
import networkx as nx


def containment_graph(zip_path, objects):
    g=nx.DiGraph()
    g.add_nodes_from(objects)
    with zipfile.ZipFile(zip_path) as archive:
        for fname in archive.namelist():
            if not fname.endswith('.json'): continue
            doc=json.loads(archive.read(fname))
            for obj in doc.get('data',[]):
                ident=str(obj.get('ObjectIdentifier',''))
                p=obj.get('ContainedBy') or {}
                if isinstance(p,dict):
                    parent=p.get('ObjectIdentifier') or p.get('objectid')
                    if parent and str(parent) in objects and ident in objects and str(parent)!=ident:
                        g.add_edge(str(parent),ident)
    return g


def make_elements(nodes, edge_info, objects, sources=(), target=None, shared=(), label_all=False, labelled_nodes=None, edge_records=None):
    node_set=set(nodes); source_set=set(sources); shared=set(shared); elements=[]
    for ident in nodes:
        obj=objects.get(ident, {})
        kind=obj.get('type','Unresolved')
        label=(obj.get('name',ident).split('@')[0][:22]
               if labelled_nodes is None or ident in labelled_nodes else '')
        classes=[]
        if ident in source_set: classes.append('source')
        if ident==target:classes.append('target')
        if ident in shared:classes.append('shared')
        elements.append({'data':{'id':ident,'label':label,'full':obj.get('name',ident),'kind':kind,'domain':obj.get('domain',''),'description':obj.get('description',''),'shared':int(ident in shared)},'classes':' '.join(classes)})
    for i,(src,dst,relation) in enumerate(edge_info):
        if src in node_set and dst in node_set:
            records=(edge_records or {}).get((src,dst),[])
            relations=list(dict.fromkeys(e['relation'] for e in records)) or [relation]
            elements.append({'data':{'id':f'v5-edge-{i}','source':src,'target':dst,
                'relation':relation,'relations':relations,
                'record_details':[{'relation':e['relation'],'record_id':e['record_id']} for e in records],
                'record_count':len(records),'record_ids':[e['record_id'] for e in records],
                'label':relation if label_all else '', 'evidence':'Loaded directory data'},'classes':'link'})
    return elements


def hierarchy(data, organizational, domain='ALL', max_nodes=85):
    objs=data['objects']; roots=[i for i,o in objs.items() if o['type']=='Domain' and (domain=='ALL' or o['domain'].upper()==domain.upper())]
    if not roots: return [],'No domain nodes found'
    # BFS follows only explicit ContainedBy records; this is a forest, not the permission graph.
    selected=[];seen=set();q=deque(roots)
    while q and len(selected)<max_nodes:
        u=q.popleft()
        if u in seen:continue
        seen.add(u);selected.append(u)
        children=sorted(organizational.successors(u),key=lambda x:objs[x]['name']) if u in organizational else []
        for v in children:
            if v not in seen:q.append(v)
    edges=[(a,b,'ContainedBy') for a,b in organizational.edges() if a in seen and b in seen]
    return make_elements(selected,edges,objs),f'AD containment tree · {len(selected)} objects · {len(edges)} explicit containment links (limited to {max_nodes} objects)'


def target_radius(data,target,domain='ALL',max_hops=3,max_nodes=48,allowed_nodes=None):
    graph=data['graph'];objs=data['objects']
    if not target or target not in graph:return [],'Choose a valid target'
    incoming=nx.single_source_shortest_path_length(graph.reverse(copy=False),target,cutoff=max_hops)
    nodes=sorted(incoming,key=lambda n:(incoming[n],objs.get(n,{}).get('name',n)))
    if domain!='ALL': nodes=[n for n in nodes if n==target or objs.get(n,{}).get('domain','').upper()==domain.upper()]
    if allowed_nodes is not None:nodes=[n for n in nodes if n in allowed_nodes or n==target]
    nodes=nodes[:max_nodes];selected=set(nodes)
    edge_lookup={}
    for edge in data['edges']:
        a,b=edge['source'],edge['target']
        if a in selected and b in selected and graph.has_edge(a,b):edge_lookup.setdefault((a,b),edge['relation'])
    # Retain connections that step toward the target before contextual cross-links.
    ranked=sorted(edge_lookup.items(),key=lambda item:(
        0 if incoming[item[0][0]]==incoming[item[0][1]]+1 else 1,
        incoming[item[0][0]]+incoming[item[0][1]],
        str(item[0])))
    # Include one shortest-path parent edge for each sampled upstream node.
    required=[]
    for node in nodes:
        if node==target:continue
        options=[((a,b),rel) for (a,b),rel in ranked
                 if a==node and incoming[b]==incoming[node]-1]
        if options:required.append(options[0])
    required_pairs={pair for pair,_ in required}
    edges=[(a,b,rel) for (a,b),rel in required]
    edges.extend((a,b,rel) for (a,b),rel in ranked
                 if (a,b) not in required_pairs) 
    edges=edges[:max(70,len(required))]
    labelled={target}|{n for n in nodes if incoming[n]==1 and n!=target}
    if len(labelled)>13: labelled={target}|set(sorted(labelled-{target},key=lambda n:objs[n]['name'])[:12])
    record_map=defaultdict(list);pairs={(a,b) for a,b,_ in edges}
    for record in data['edges']:
        if (record['source'],record['target']) in pairs:
            record_map[(record['source'],record['target'])].append(record)
    elements=make_elements(nodes,edges,objs,target=target,labelled_nodes=labelled,edge_records=record_map)
    # Place the chosen target at the center, with the upstream objects in hop rings.
    rings=defaultdict(list)
    for ident in nodes:rings[incoming[ident]].append(ident)
    coords={target:{'x':500,'y':360}}
    for hop,members in rings.items():
        if hop==0:continue
        radius=hop*145
        for j,ident in enumerate(members):
            angle=2*math.pi*j/len(members)-math.pi/2
            coords[ident]={'x':500+radius*math.cos(angle),'y':360+radius*math.sin(angle)}
    for element in elements:
        ident=element['data'].get('id')
        if 'source' not in element['data'] and ident in coords:element['position']=coords[ident]
    return elements,f'Target-centered graph · {len(nodes)} sampled objects · {len(edges)} displayed directed links · up to {max_hops} hops · hover for full identities'


def explore(data,focus,domain='ALL',max_hops=2,max_nodes=48):
    graph=data['graph'];objs=data['objects']
    if not focus or focus not in graph:return [],'Choose a valid account'
    undirected=graph.to_undirected(as_view=True)
    distances=nx.single_source_shortest_path_length(undirected,focus,cutoff=max_hops)
    nodes=sorted(distances,key=lambda n:(distances[n],objs.get(n,{}).get('name',n)))
    if domain!='ALL':nodes=[n for n in nodes if n==focus or objs.get(n,{}).get('domain','').upper()==domain.upper()]
    nodes=nodes[:max_nodes];selected=set(nodes)
    edge_lookup={}
    for e in data['edges']:
        a,b=e['source'],e['target']
        if a in selected and b in selected and graph.has_edge(a,b):edge_lookup.setdefault((a,b),e['relation'])
    # Prefer edges between adjacent BFS layers, then a bounded set of cross-links.
    ranked=sorted(edge_lookup.items(),key=lambda item:(
        0 if abs(distances[item[0][0]]-distances[item[0][1]])==1 else 1,
        min(distances[item[0][0]],distances[item[0][1]]),str(item[0])))
    # Keep one connection to the preceding ring for each displayed neighbour.
    required=[]
    for node in nodes:
        if node==focus:continue
        options=[((a,b),rel) for (a,b),rel in ranked
                 if ((a==node and distances[b]==distances[node]-1)
                  or (b==node and distances[a]==distances[node]-1))]
        if options:required.append(options[0])
    required_pairs={pair for pair,_ in required}
    edges=[(a,b,rel) for (a,b),rel in required]
    edges.extend((a,b,rel) for (a,b),rel in ranked
                 if (a,b) not in required_pairs)
    edges=edges[:max(70,len(required))]
    labelled={focus}|{n for n in nodes if distances[n]==1}
    if len(labelled)>13:labelled={focus}|set(sorted(labelled-{focus},key=lambda n:objs[n]['name'])[:12])
    selected_pairs={(a,b) for a,b,_ in edges}
    records=defaultdict(list)
    for e in data['edges']:
        if (e['source'],e['target']) in selected_pairs:records[(e['source'],e['target'])].append(e)
    return make_elements(nodes,edges,objs,sources=[focus],labelled_nodes=labelled,edge_records=records),f'Exploration · {len(nodes)} sampled objects · {len(edges)} displayed links · up to {max_hops} undirected steps (arrows show original direction) · hover for full identities'

def explore_overview(data,domain='ALL',max_hops=2,max_nodes=48):
    """Bounded overview of highly connected directory objects, not the entire graph."""
    graph=data['graph'];objects=data['objects']
    eligible={n for n in graph if domain=='ALL' or
              objects.get(n,{}).get('domain','').upper()==(domain or '').upper()}
    if not eligible:return [],'No objects in the chosen domain'
    degree=lambda n:graph.in_degree(n)+graph.out_degree(n)
    hubs=sorted(eligible,key=lambda n:(-degree(n),objects.get(n,{}).get('name',n)))[:6]
    neighborhood=graph.to_undirected(as_view=True)
    # Expand breadth-first from all hubs, one ring per selected hop.
    selected=list(hubs[:max_nodes]);seen=set(selected);frontier=list(selected)
    for _ in range(max_hops):
        candidates={neighbor for hub in frontier for neighbor in neighborhood.neighbors(hub)
                    if neighbor in eligible and neighbor not in seen}
        frontier=sorted(candidates,key=lambda n:(-degree(n),objects.get(n,{}).get('name',n),str(n)))[:max_nodes-len(selected)]
        selected.extend(frontier);seen.update(frontier)
        if not frontier or len(selected)>=max_nodes:break
    chosen=set(selected)
    raw_pairs={}
    for e in data['edges']:
        a,b=e['source'],e['target']
        if a in chosen and b in chosen and graph.has_edge(a,b):
            raw_pairs.setdefault((a,b),e['relation'])
    ranked=sorted(raw_pairs.items(),key=lambda item:(
        0 if item[0][0] in hubs or item[0][1] in hubs else 1,
        -degree(item[0][0])-degree(item[0][1]),str(item[0])))
    edges=[(a,b,rel) for (a,b),rel in ranked[:70]]
    records=defaultdict(list);chosen_pairs={(a,b) for a,b,_ in edges}
    for e in data['edges']:
        if (e['source'],e['target']) in chosen_pairs:records[(e['source'],e['target'])].append(e)
    elements=make_elements(selected,edges,objects,sources=hubs[:1],labelled_nodes=set(hubs),edge_records=records)
    return elements,(f'Overall connection sample · {len(selected)} of {len(eligible)} eligible objects · '
                     f'{len(edges)} displayed links · up to {max_hops} steps from sampled hubs · not a complete network')
