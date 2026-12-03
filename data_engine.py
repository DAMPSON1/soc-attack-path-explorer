"""BloodHound CE JSON sample data parser for teaching/visual analysis.
Only a conservative subset of explicit relationships is interpreted as traversable.
Not an exploitation or remediation engine. All analytics are illustrative reachability.
"""
import json, zipfile, collections, functools, pathlib
import networkx as nx

TRAVERSABLE = {'MemberOf','GenericAll','GenericWrite','WriteDacl','WriteOwner','Owns','AddMember','ForceChangePassword','AllExtendedRights','AddSelf','GetChanges','GetChangesAll','DCSync','AllowedToAct','AllowedToDelegate','AdminTo','CanRDP','ExecuteDCOM','HasSession','ReadLAPSPassword','ReadGMSAPassword','WriteSPN','AddKeyCredentialLink'}

def load_data(zip_path):
    objects={}; raw=[]; domains=set(); sections=collections.Counter()
    with zipfile.ZipFile(zip_path) as z:
        for filename in z.namelist():
            if not filename.endswith('.json'):continue
            doc=json.loads(z.read(filename)); kind=doc.get('meta',{}).get('type','Unknown'); sections[kind]+=len(doc.get('data',[]))
            for ob in doc.get('data',[]):
                sid=ob.get('ObjectIdentifier');prop=ob.get('Properties') or {}
                if not sid:continue
                domain=prop.get('domain','') or ''
                if domain:domains.add(domain)
                objects[sid]={'id':sid,'name':prop.get('name') or sid,'type':kind.rstrip('s').title(), 'domain':domain, 'description':prop.get('description') or ''}
                raw.append((sid,ob,kind))
    # Each edge includes raw source evidence (not assumed to be exploitable).
    edges=[]
    def add(src,dst,rel,evidence):
        if not src or not dst:return
        edges.append({'source':str(src),'target':str(dst),'relation':rel,'evidence':evidence})
    for sid,ob,kind in raw:
        for a in ob.get('Aces',[]) or []:
            if not isinstance(a,dict):continue
            add(a.get('PrincipalSID'),sid,a.get('RightName','ACL'), 'Aces')
        if kind=='groups':
            for a in ob.get('Members',[]) or []:
                add(a.get('ObjectIdentifier'),sid,'MemberOf','Members')
        # Explicit fields; more complex BloodHound edges need semantics beyond simple traversal.
        for entry in ob.get('AllowedToAct',[]) or []:
            add(entry.get('ObjectIdentifier'),sid,'AllowedToAct','AllowedToAct')
        for entry in ob.get('AllowedToDelegate',[]) or []:
            add(sid,entry.get('ObjectIdentifier'),'AllowedToDelegate','AllowedToDelegate')
        for entry in ob.get('HasSIDHistory',[]) or []:
            if isinstance(entry,dict):add(sid,entry.get('ObjectIdentifier'),'HasSIDHistory','HasSIDHistory')
        for entry in ob.get('Sessions',[]) or []:
            if isinstance(entry,dict):add(entry.get('ObjectIdentifier'),sid,'HasSession','Sessions')
    for i, e in enumerate(edges):
        e['record_id'] = i
    # Synthetic records are NOT created. Unresolved referenced SIDs are retained with explicit label.
    for e in edges:
        for id in (e['source'],e['target']):
            if id not in objects:objects[id]={'id':id,'name':id,'type':'Unresolved','domain':'','description':'Referenced by input; no matching object record'}
    multi=nx.MultiDiGraph()
    for sid,attr in objects.items():multi.add_node(sid,**attr)
    for n,e in enumerate(edges):multi.add_edge(e['source'],e['target'],key=n,**{'relation':e['relation'],'evidence':e['evidence']})
    simple=nx.DiGraph();simple.add_nodes_from(multi.nodes(data=True))
    for e in edges:
        if e['relation'] in TRAVERSABLE:simple.add_edge(e['source'],e['target'])
    return {'objects':objects,'edges':edges,'multi':multi,'graph':simple,'domains':sorted(domains),'sections':dict(sections),'raw_count':len(raw)}

def candidates(data,domain=None):
    obj=data['objects']
    users=[(i,v) for i,v in obj.items() if v['type']=='User' and (not domain or v['domain']==domain)]
    targets=[(i,v) for i,v in obj.items() if v['type']=='Group' and ('DOMAIN ADMINS@' in v['name'].upper() or 'ENTERPRISE ADMINS@' in v['name'].upper()) and (not domain or v['domain']==domain)]
    return sorted(users,key=lambda x:x[1]['name']),sorted(targets,key=lambda x:x[1]['name'])

def graph_after_removal(data, removed=None):
    """Return a directed reachability graph after excluding ONE raw relationship record.

    An edge (A,B) remains traversable if another permitted relationship from
    A to B is still present. This is a graph-only simulation, never an AD edit.
    """
    if removed is None:
        return data['graph']
    try:
        record_id = int(removed)
    except (TypeError, ValueError):
        return data['graph']
    if not 0 <= record_id < len(data['edges']):
        return data['graph']
    record = data['edges'][record_id]
    if record['relation'] not in TRAVERSABLE:
        return data['graph']
    a, b = record['source'], record['target']
    graph = data['graph'].copy()
    other = any(e['source'] == a and e['target'] == b and e['relation'] in TRAVERSABLE and e['record_id'] != record_id
                for e in data['edges'])
    if not other and graph.has_edge(a, b):
        graph.remove_edge(a, b)
    return graph


def structural_indicators(data, user_ids, target_ids, removed=None):
    """Descriptive graph measurements, not validated cyber-risk probabilities."""
    graph = graph_after_removal(data, removed)
    distances = {target: nx.single_source_shortest_path_length(graph.reverse(copy=False), target)
                 for target in target_ids if target in graph}
    items = []
    for uid in user_ids:
        if uid not in graph:
            continue
        lengths = [d[uid] for t, d in distances.items() if uid in d and uid != t]
        items.append({'id': uid, 'targets': len(lengths),
                      'shortest': min(lengths) if lengths else None,
                      'direct_out': graph.out_degree(uid)})
    return items


def simulation_impact(data, user_ids, target_ids, removed=None):
    """Compare before/after reachable account-target pairs and selected relationships."""
    before = structural_indicators(data, user_ids, target_ids)
    after = structural_indicators(data, user_ids, target_ids, removed)
    before_map = {v['id']:v['targets'] for v in before}
    after_map = {v['id']:v['targets'] for v in after}
    return {'before_pairs':sum(before_map.values()), 'after_pairs':sum(after_map.values()),
            'lost_pairs':sum(before_map.values())-sum(after_map.values()),
            'affected_accounts':sum(after_map[k]<v for k,v in before_map.items())}

def analyze(data, sources, target, removed=None, max_paths=3):
    graph=graph_after_removal(data, removed)
    result={}
    for src in sources:
        try:
            # Limit display to 3 shortest simple routes, bounded to a subgraph for visualization.
            generator=nx.shortest_simple_paths(graph,src,target)
            paths=[]
            for p in generator:
                if len(p)>14:break
                paths.append(p)
                if len(paths)>=max_paths:break
            result[src]=paths
        except (nx.NetworkXNoPath,nx.NodeNotFound):result[src]=[]
    return result

def summary(data):
    c=collections.Counter(e['relation'] for e in data['edges'])
    return {'raw_objects':data['raw_count'],'indexed_nodes':len(data['objects']),'raw_links':len(data['edges']),'traversable_links':data['graph'].number_of_edges(),'domains':data['domains'],'by_relation':dict(c.most_common())}
