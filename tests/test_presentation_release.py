"""Repeatable demo and final multi-record workflows."""
import base64
from pathlib import Path
import tempfile
from types import SimpleNamespace
from unittest.mock import patch
import networkx as nx
import app
from data_import import prepare_input
from data_engine import load_data, analyze, graph_after_removal, simulation_impact
from permission_guide import PERMISSIONS, SECOND_EXAMPLES, entry, describe
from simulation_views import comparison_figure

ROOT=Path(__file__).resolve().parents[1]

def test_demo_scenarios():
    with tempfile.TemporaryDirectory() as tmp:
        _,_=prepare_input(ROOT/'import_examples/presentation_demo.json',Path(tmp)/'demo.zip')
        data=load_data(Path(tmp)/'demo.zip')
        assert [e['relation'] for e in data['edges']][3:7]==['GenericWrite','WriteDacl','MemberOf','MemberOf']
        assert analyze(data,['U1','U2','U3'],'G2')=={'U1':[['U1','G1','G2']], 'U2':[['U2','G2'],['U2','G1','G2']], 'U3':[]}
        assert graph_after_removal(data,[3,4]).has_edge('G1','G2')
        assert not graph_after_removal(data,[3,4,5]).has_edge('G1','G2')
        assert analyze(data,['U2'],'G2',[6])['U2']==[['U2','G1','G2']]
        assert analyze(data,['U1','U2'],'G2',[3,4,5,6])=={'U1':[], 'U2':[]}
        assert simulation_impact(data,['U1','U2','U3'],['G2'],[3,4,5,6])['lost_pairs']==2
        fig=comparison_figure(data,['U1','U2'],'G2',[3,4])
        hover=' '.join(str(t.hovertemplate) for t in fig.data)
        assert 'GenericWrite · record #3' in hover and 'WriteDacl · record #4' in hover and 'MemberOf · record #5' in hover
        fig=comparison_figure(data,['U1','U2'],'G2',[3,4,5,6])
        assert sum(t.line.dash=='dash' for t in fig.data if t.mode=='lines')==2
        assert data['graph'].has_edge('G1','G2')

def test_dictionary_complete_and_standalone():
    assert {e['relation'] for e in app.BASE_DATA['edges']} <= set(PERMISSIONS)
    assert set(PERMISSIONS)==set(SECOND_EXAMPLES)
    for name in PERMISSIONS:
        assert len(describe(name)[1])>15 and len(SECOND_EXAMPLES[name])>15
    assert entry('FutureRelationship')['status']=='needs_definition'
    callback=app.app.callback_map['network.stylesheet']
    assert all(i['id']!='permission-select' for i in callback['inputs'])

def test_upload_and_application_callbacks():
    raw=(ROOT/'import_examples/presentation_demo.json').read_bytes()
    contents='data:application/json;base64,'+base64.b64encode(raw).decode()
    with app.server.test_request_context('/'):
        _,token=app.preview_upload(contents,'presentation_demo.json')
        assert token
        with patch.object(app,'ctx',SimpleNamespace(triggered_id='confirm-dataset')):
            assert app.activate_dataset(1,0,token).startswith('/?dataset=')
        assert app.active_data()['objects']['U1']['name']=='Alice@EXAMPLE.LOCAL'
        assert not app.simulation_button_disabled([3,4])
        assert app.simulation_button_disabled([])
        with patch.object(app,'ctx',SimpleNamespace(triggered_id='remove')):
            assert app.change_removed(1,0,['U1','U2'],'G2',[3,4])==[3,4]
        result=app.update_simulation_comparison(['U1','U2'],'G2',[3,4],None)
        assert 'Connection still supported' in str(result[2])
        result=app.update_simulation_comparison(['U1','U2'],'G2',[3,4,5,6],None)
        assert 'Access interrupted' in str(result[2])
        assert app.update_simulation_comparison(['U1'],'G2',None,None)[2]==[]
        for mode in ('paths','hierarchy','target','explore'):
            assert app.redraw(['U1'],'G2','preset',None,mode,'ALL',2,'focus')[0]
        assert app.matrix_figure('ALL',['U1','U2','U3'],None,'selected','G2','all').data
        with patch.object(app,'ctx',SimpleNamespace(triggered_id='reach-matrix')):
            assert app.linked_select({'points':[{'customdata':'U2|||G2'}]},[],['U1'],'G2','matrix-view',None)==(['U2'],'G2','network-view')
        options=app.record_choices('all','record #6',['U1','U2'],'G2','ALL',[3,4])
        assert {3,4,6} <= {x['value'] for x in options}
        with patch.object(app,'ctx',SimpleNamespace(triggered_id='restore-dataset')):
            assert app.activate_dataset(0,1,None)=='/?dataset=sample'
        assert app.active_data() is app.BASE_DATA

def test_http_pages():
    client=app.server.test_client()
    for path in ('/','/_dash-layout','/_dash-dependencies','/alternatives/parallel-coordinates','/alternatives/sunburst'):
        assert client.get(path).status_code==200

def test_builtin_demo():
    with app.server.test_request_context('/'):
        assert app.activate_presentation_demo(1)=='/?dataset=presentation'
        assert app.active_data()['objects']['U1']['name']=='Alice@EXAMPLE.LOCAL'
        assert app.analyze(app.active_data(),['U1','U2'],'G2',[3,4,5,6])=={'U1':[], 'U2':[]}
