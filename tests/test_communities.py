import app
from community_views import communities, overview, extract
from data_engine import graph_after_removal
import networkx as nx

def test_community_partition_and_extraction():
    d=app.BASE_DATA
    groups,member,cross,bridges,g=communities(d)
    assert len(member)==len(d['graph'])==sum(map(len,groups))
    assert communities(d)[0]==groups
    assert sum(cross.values())==sum(member[a]!=member[b] for a,b in d['graph'].edges)
    els,opts,cap=overview(d)
    assert len(opts)==len(groups) and len(els)>len(groups)
    for hop in range(5):
        elements,users,rows,caption=extract(d,'ALL','0',hop)
        ids={e['data']['id'] for e in elements if 'source' not in e['data']}
        assert len(ids)<=80 and ids
        if hop==0:assert ids<=set(groups[0])
        for e in elements:
            x=e['data']
            if 'source' in x:
                assert x['source'] in ids and x['target'] in ids and x['record_details']
    assert rows and users

def test_bundled_demo_scenarios():
    d=app.BASE_DATA; ids={v['name']:k for k,v in d['objects'].items()}
    t=ids['DOMAIN ADMINS@GHOST.CORP']
    accounts=['ALICE@PHANTOM.CORP','BM@WRAITH.CORP','BH@GHOST.CORP','BOB@PHANTOM.CORP']
    for rem,expected in [([], [4,5,1,None]),([4810,4811],[4,5,1,None]),([4810,4811,4812],[5,6,1,None]),([4810,4811,4812,4816],[5,6,None,None])]:
        g=graph_after_removal(d,rem)
        assert [nx.shortest_path_length(g,ids[n],t) if nx.has_path(g,ids[n],t) else None for n in accounts]==expected

def test_community_dash_callbacks():
    client=app.server.test_client()
    def post(prefix,inputs,changed,state=None):
        key=next(k for k in app.app.callback_map if k.startswith(prefix))
        meta=app.app.callback_map[key]
        outputs=[{'id':o.component_id,'property':o.component_property} for o in meta['output']]
        r=client.post('/_dash-update-component',json={'output':key,'outputs':outputs,'inputs':inputs,'state':state or [],'changedPropIds':[changed]})
        assert r.status_code==200
        return r.get_json()['response']
    result=post('..community-overview.elements',[{'id':'domain','property':'value','value':'ALL'},{'id':'community-overview','property':'tapNodeData','value':{'id':'0'}}],'community-overview.tapNodeData')
    assert result['community-select']['value']=='0'
    result=post('..community-detail.elements',[{'id':'domain','property':'value','value':'ALL'},{'id':'community-select','property':'value','value':'0'},{'id':'community-hops','property':'value','value':1}],'community-hops.value')
    assert result['community-detail']['elements']
    uid=next(o['value'] for o in result['community-account']['options'] if o['label']=='BM@WRAITH.CORP')
    key=next(k for k,v in app.app.callback_map.items() if any(i['id']=='community-investigate' for i in v['inputs']))
    result=post(key,[{'id':'community-investigate','property':'n_clicks','value':1}],'community-investigate.n_clicks',[{'id':'community-account','property':'value','value':uid}])
    assert result['accounts']['value']==[uid] and result['main-view']['value']=='network-view' and result['viz-mode']['value']=='paths'
