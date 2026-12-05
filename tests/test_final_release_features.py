"""Regression checks for the final permission-explanation and graph-scope features."""
import unittest
from pathlib import Path
import networkx as nx
import app
from data_engine import TRAVERSABLE
from permission_guide import PERMISSIONS, describe, catalog, entry, dataset_terms
from simulation_views import comparison_figure
from visual_modes import explore_overview, target_radius


class FinalReleaseChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=app.active_data()
        users,targets=app.candidates(cls.data)
        cls.target=targets[0][0]
        cls.start=next(u for u,_ in users if nx.has_path(cls.data['graph'],u,cls.target))

    def test_all_records_dropdown_search(self):
        edge=next(e for e in self.data['edges'] if e['relation'] in TRAVERSABLE)
        number=str(edge['record_id'])
        for query in (number, '#'+number, 'record #'+number, edge['relation']):
            with self.subTest(query=query):
                found=app.record_choices('all',query,[self.start],self.target,'ALL',None)
                self.assertTrue(found)
                if number in query:self.assertIn(edge['record_id'],[x['value'] for x in found])
        default=app.record_choices('all','',[self.start],self.target,'ALL',None)
        self.assertGreater(len(default),0)
        self.assertLessEqual(len(default),30)
        retained=app.record_choices('all','no_match_here',[self.start],self.target,'ALL',edge['record_id'])
        self.assertIn(edge['record_id'],[x['value'] for x in retained])
        source=(Path(__file__).resolve().parents[1]/'app.py').read_text()
        self.assertIn("Input('remove-edge','search_value')",source)
        self.assertNotIn("Input('record-search','value')",source)

    def test_glossary_covers_every_traversable_relation(self):
        self.assertFalse(TRAVERSABLE-set(PERMISSIONS))
        for relation in TRAVERSABLE:
            fields=describe(relation)
            self.assertEqual(len(fields),4)
            self.assertTrue(all(len(text)>15 for text in fields[1:]))
        self.assertIn('access-control list',str(app.permission_definition('WriteDacl')))
        self.assertIn('Who normally needs this?',str(app.permission_definition('WriteDacl')))

    def test_dictionary_is_standalone_and_explains_multiple_examples(self):
        import inspect
        self.assertGreaterEqual(len(PERMISSIONS),60)
        item=entry('WriteDacl',self.data)
        self.assertEqual(item['status'],'explained')
        self.assertEqual(len(item['examples']),2)
        self.assertNotEqual(item['examples'][0],item['examples'][1])
        self.assertIn('In simple words',str(app.permission_definition('WriteDacl')))
        self.assertIn('Everyday examples',str(app.permission_definition('WriteDacl')))
        self.assertNotIn('permission-select',inspect.getsource(app.highlight_neighbors))
        options=app.serve_layout()
        self.assertIsNotNone(options)

    def test_dynamic_unknown_names_are_explicitly_unverified(self):
        data={'edges':[{'relation':'UnmappedRight2026'},{'relation':'WriteDacl'}]}
        self.assertIn('UnmappedRight2026',catalog(data))
        self.assertEqual(entry('UnmappedRight2026',data)['status'],'needs_definition')
        self.assertIn('not verified',entry('UnmappedRight2026',data)['meaning'])
        self.assertEqual(entry('UnmappedRight2026',data)['examples'],[])
        self.assertNotIn('UnmappedRight2026',PERMISSIONS)

    def test_bounded_overall_and_focused_graphs(self):
        elements,caption=explore_overview(self.data,'ALL',2)
        nodes=[e for e in elements if 'source' not in e['data']]
        edges=[e for e in elements if 'source' in e['data']]
        self.assertLessEqual(len(nodes),48)
        self.assertLessEqual(len(edges),70)
        self.assertIn('not a complete network',caption)
        self.assertTrue(any(e['data'].get('record_details') for e in edges))
        focused,_=target_radius(self.data,self.target,'ALL',2,allowed_nodes={self.target})
        overall,_=target_radius(self.data,self.target,'ALL',2)
        self.assertLessEqual(len(focused),len(overall))
        self.assertEqual(len(app.redraw([self.start],self.target,'preset',None,'explore','ALL',2,'overall')),7)
        self.assertEqual(len(app.redraw([self.start],self.target,'preset',None,'target','ALL',2,'focus')),7)

    def test_changed_connection_visibly_names_remaining_permission(self):
        data={'objects':{'a':{'name':'ALICE','type':'User'},
                         'b':{'name':'HELPDESK','type':'Group'},
                         'c':{'name':'DOMAIN ADMINS','type':'Group'}},
              'edges':[{'source':'a','target':'b','relation':'WriteDacl','record_id':0},
                       {'source':'a','target':'b','relation':'GenericAll','record_id':1},
                       {'source':'b','target':'c','relation':'MemberOf','record_id':2}]}
        graph=nx.DiGraph();graph.add_edges_from([('a','b'),('b','c')]);data['graph']=graph
        figure=comparison_figure(data,['a'],'c',0)
        texts=[str(t) for trace in figure.data for t in (trace.text or [])]
        self.assertTrue(any('GenericAll' in t for t in texts))
        changed=[t for t in figure.data if t.customdata is not None and 'changed' in t.customdata]
        self.assertTrue(any('GenericAll' in (t.hovertemplate or '') for t in changed))
        self.assertTrue(any('record #1' in (t.hovertemplate or '') for t in changed))

if __name__=='__main__':unittest.main()
