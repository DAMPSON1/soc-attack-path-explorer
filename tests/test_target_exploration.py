import networkx as nx
import app
from visual_modes import target_radius
from data_engine import graph_after_removal
from unittest.mock import patch
from types import SimpleNamespace

def test_multi_target_matrix_graph_and_simulation():
    d=app.BASE_DATA
    names={v['name']:k for k,v in d['objects'].items()}
    sources=[names[n] for n in ['ALICE@PHANTOM.CORP','BM@WRAITH.CORP','BH@GHOST.CORP','BOB@PHANTOM.CORP']]
    targets=[names[n] for n in ['DOMAIN ADMINS@GHOST.CORP','DOMAIN ADMINS@PHANTOM.CORP']]
    fig=app.matrix_figure('ALL',sources,None,'selected',targets,'selected')
    cells={c:txt for row,labels in zip(fig.data[0].customdata,fig.data[0].text) for c,txt in zip(row,labels)}
    for src,expected in zip(sources,[(4,2),(5,4),(1,None),(None,None)]):
        for t,n in zip(targets,expected):
            assert cells[src+'|||'+t]==('—' if n is None else f'{n} '+('hop' if n==1 else 'hops'))
    elements=app.redraw(sources,targets,'preset',None,'paths','ALL',2)[0]
    assert {e['data']['id'] for e in elements if 'target' in e.get('classes','').split()}==set(targets)
    output=app.update_simulation_comparison(sources,targets,[4810,4811,4812,4816],None)
    assert '5 → 4 reachable pairs' in str(output[2])
    assert len(output[1][0].children[1].children)==8
    options,_=app.select_simulation_route(sources,targets,[4810,4811,4812,4816])
    assert all(any(o['value'].startswith(t+'|||') for o in options) for t in targets)
    assert app.center_options(targets,targets[1])[1]==targets[1]

def test_radial_filters_hops_and_path_highlight():
    d=app.BASE_DATA
    target=next(k for k,v in d['objects'].items() if v['name']=='DOMAIN ADMINS@GHOST.CORP')
    counts=[]
    for hops in range(1,5):
        elements,caption=target_radius(d,target,max_hops=hops,object_type='User')
        g=nx.DiGraph()
        g.add_nodes_from(e['data']['id'] for e in elements if 'source' not in e['data'])
        g.add_edges_from((e['data']['source'],e['data']['target']) for e in elements if 'source' in e['data'])
        users=[e['data']['id'] for e in elements if e['data'].get('kind')=='User']
        counts.append(len(users))
        assert all(nx.has_path(g,u,target) for u in users)
        assert all(nx.shortest_path_length(g,u,target)<=hops for u in users)
    assert counts==[4,6,20,21]
    u=next(u for u in users if d['objects'][u]['name']=='ALICE@PHANTOM.CORP')
    styles=app.highlight_neighbors(u,elements,15,34)
    route=nx.shortest_path(g,u,target)
    assert all(any(s['selector']==f'[id = "{n}"]' and s['style'].get('opacity')==1 for s in styles) for n in route)
    assert app.add_discovered(1,u,[])[0]==[u]

def test_three_tabs_and_callback_routes():
    client=app.server.test_client()
    layout=client.get('/_dash-layout')
    assert layout.status_code==200
    assert b'Community exploration' not in layout.data
    assert b'Target-centered exploration' in layout.data
    assert b'High-value targets' in layout.data
    assert client.get('/_dash-dependencies').status_code==200
