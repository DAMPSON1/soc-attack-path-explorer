import networkx as nx
from visual_modes import target_radius, explore, explore_overview

def dataset():
    # Six high-degree hubs linked to a chain with four successive outer layers.
    g=nx.DiGraph()
    for i in range(6):
        for j in range(6):
            if i!=j:g.add_edge(f'h{i}',f'h{j}')
    g.add_edges_from([('a','h0'),('b','a'),('c','b'),('d','c'),('h0','out')])
    return {'graph':g,'objects':{n:{'name':n,'type':'User','domain':'DEMO'} for n in g},
            'edges':[{'source':a,'target':b,'relation':'MemberOf','record_id':i} for i,(a,b) in enumerate(g.edges)]}

def ids(result):
    return {e['data']['id'] for e in result[0] if 'source' not in e['data']}

def test_hops_all_scopes():
    data=dataset()
    for hops in range(1,5):
        expected=set('abcd'[:hops])
        assert ids(target_radius(data,'h0',max_hops=hops)) & set('abcd') == expected
        assert ids(target_radius(data,'h0',max_hops=hops,allowed_nodes=set('abcd')|{'h0'})) == expected|{'h0'}
        assert ids(explore(data,'h0',max_hops=hops)) & set('abcd') == expected
        assert ids(explore_overview(data,max_hops=hops)) & set('abcd') == expected
        assert 'out' not in ids(target_radius(data,'h0',max_hops=hops))
        assert 'out' in ids(explore(data,'h0',max_hops=hops))
