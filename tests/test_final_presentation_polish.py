"""Final presentation checks for evidence interaction, readability, and consistency."""
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import unittest
import networkx as nx

import app
from data_engine import TRAVERSABLE
from simulation_views import comparison_figure

ROOT=Path(__file__).resolve().parents[1]


class FinalPresentationChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=app.active_data()
        users,targets=app.candidates(cls.data)
        cls.target=targets[0][0]
        cls.source=next(u for u,_ in users if nx.has_path(cls.data['graph'],u,cls.target))

    def test_network_edge_evidence_on_hover_and_click(self):
        records=[
            {'relation':'WriteDacl','record_id':2328},
            {'relation':'GenericAll','record_id':2329},
            {'relation':'WriteDacl','record_id':2330}]
        edge={'relation':'WriteDacl','relations':['WriteDacl','GenericAll'],
              'record_details':records,'record_count':3}
        rendered=app.edge_evidence_card(edge)
        self.assertEqual(len(rendered[1].children),2)
        self.assertIn('#2328',str(rendered[1].children[0].children[1].children))
        self.assertIn('#2330',str(rendered[1].children[0].children[1].children))
        self.assertIn('#2329',str(rendered[1].children[1].children[1].children))
        for prop,inputs in [
            ('network.mouseoverEdgeData',(edge,None,None,None)),
            ('network.tapEdgeData',(None,edge,None,None))]:
            with self.subTest(prop=prop):
                with patch.object(app,'ctx',SimpleNamespace(triggered_prop_ids={prop:prop})):
                    cards,style=app.edge_hover_card(*inputs)
                self.assertEqual(style['display'],'block')
                self.assertEqual(len(cards),2)
        with patch.object(app,'ctx',SimpleNamespace(
                triggered_prop_ids={'network.mouseoverNodeData':'network.mouseoverNodeData'})):
            _,style=app.edge_hover_card(edge,None,{'id':'x'},None)
        self.assertEqual(style['display'],'none')

    def test_matrix_says_hops_in_cells_and_hover(self):
        fig=app.matrix_figure('ALL',[self.source],None,'selected',self.target,'selected')
        self.assertEqual(len(fig.data),1)
        cell=fig.data[0]
        self.assertIn('hop',cell.text[0][0])
        self.assertIn('Shortest path',cell.hovertemplate)
        self.assertEqual(cell.texttemplate,'%{text}')
        self.assertLessEqual(fig.layout.height,680)

    def test_simulation_annotation_and_click_access(self):
        selected=[self.source]
        options=app.record_choices('paths','',selected,self.target,'ALL',None)
        self.assertTrue(options)
        record_id=options[0]['value']
        fig=comparison_figure(self.data,selected,self.target,record_id)
        annotations=[str(a.text) for a in fig.layout.annotations]
        self.assertFalse(any('Hover / click:' in a for a in annotations),
                         'A callout over the changed nodes obscures the evidence')
        change_traces=[t for t in fig.data if t.customdata is not None
                       and 'changed' in t.customdata]
        self.assertTrue(change_traces)
        click={'points':[{'customdata':'changed'}]}
        rows,style=app.click_changed_connection(click,record_id)
        self.assertEqual(style['display'],'block')
        self.assertTrue(any('Excluded:' in str(getattr(row,'children','')) for row in rows))
        _,hidden=app.click_changed_connection({'points':[{'customdata':'other'}]},record_id)
        self.assertEqual(hidden['display'],'none')
        _,reset=app.click_changed_connection(click,None)
        self.assertEqual(reset['display'],'none')

    def test_alternative_graph_views_are_readable_and_bounded(self):
        from visual_modes import explore, target_radius
        for label,view in [
            ('Exploration',explore(self.data,self.source,'ALL',2)),
            ('Target-centered',target_radius(self.data,self.target,'ALL',2))]:
            with self.subTest(view=label):
                elements,caption=view
                nodes=[e for e in elements if 'source' not in e['data']]
                edges=[e for e in elements if 'source' in e['data']]
                self.assertLessEqual(len(nodes),48)
                self.assertLessEqual(len(edges),70)
                self.assertLessEqual(sum(bool(e['data'].get('label')) for e in nodes),13)
                self.assertIn('sampled objects',caption)
                self.assertIn('hover',caption.lower())
                self.assertTrue(edges)
                for e in edges:
                    self.assertEqual(e['data'].get('label'),'')

    def test_visible_instructions_and_theme(self):
        source=(ROOT/'app.py').read_text(encoding='utf8')
        css=(ROOT/'assets/zz_account_polish.css').read_text(encoding='utf8')
        self.assertIn('ⓘ  Hover or click a connection',source)
        self.assertIn('ⓘ  Hover over the amber dotted line',source)
        self.assertIn('background:#edf4fc',css)
        self.assertIn('#397dcc',(ROOT/'app.py').read_text(encoding='utf8'))
        self.assertIn('#2b70b5',(ROOT/'simulation_views.py').read_text(encoding='utf8'))
        self.assertIn('.simulation-hover-hint',css)
        self.assertIn('.simulation-click-evidence',css)


if __name__=='__main__':
    unittest.main()
