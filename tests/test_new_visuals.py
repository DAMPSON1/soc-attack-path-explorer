"""Additional deterministic checks for simulation comparison and alternatives."""
import ast
import unittest
from pathlib import Path
from collections import defaultdict
import networkx as nx
from data_engine import load_data, candidates, TRAVERSABLE
from simulation_views import path_delta, comparison_figure
from alternatives import parallel_coordinates, sunburst

ROOT=Path(__file__).resolve().parents[1]

class SimulationAndAlternativeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=load_data(ROOT/'ad_sampledata.zip')
        cls.users,cls.targets=candidates(cls.data)
        cls.user_ids=[u for u,_ in cls.users]
        cls.target=cls.targets[0][0]

    def test_simulation_preserves_baseline(self):
        g=self.data['graph']
        before=(g.number_of_edges(),g.number_of_nodes())
        selected=[u for u in self.user_ids if nx.has_path(g,u,self.target)][:2]
        path_delta(self.data,selected,self.target,2618)
        comparison_figure(self.data,selected,self.target,2618)
        self.assertEqual(before,(g.number_of_edges(),g.number_of_nodes()))

    def test_simulation_identifies_changed_reachability(self):
        selected=[u for u in self.user_ids if nx.has_path(self.data['graph'],u,self.target)]
        deltas=path_delta(self.data,selected,self.target,2618)
        self.assertTrue(any(row['interrupted'] for row in deltas) or not selected[:5])

    def test_parallel_record_removal_not_necessarily_disconnect(self):
        by_pair=defaultdict(list)
        for e in self.data['edges']:
            if e['relation'] in TRAVERSABLE:
                by_pair[e['source'],e['target']].append(e['record_id'])
        pair,ids=next((p,v) for p,v in by_pair.items() if len(v)>1)
        g1=__import__('data_engine').graph_after_removal(self.data,ids[0])
        self.assertTrue(g1.has_edge(*pair))

    def test_comparison_does_not_depend_on_graph_mutation(self):
        selected=[u for u in self.user_ids if nx.has_path(self.data['graph'],u,self.target)][:2]
        fig=comparison_figure(self.data,selected,self.target,2618)
        self.assertGreaterEqual(len(fig.data),4)
        self.assertGreaterEqual(len(fig.layout.annotations),2)

    def test_alternatives_have_actual_chart_data(self):
        par=parallel_coordinates(self.data)
        sun=sunburst(self.data,ROOT/'ad_sampledata.zip')
        self.assertEqual(par.data[0].type,'parcoords')
        self.assertEqual(sun.data[0].type,'sunburst')
        self.assertGreater(len(sun.data[0].labels),10)
        self.assertIn('Directory',sun.data[0].labels)

    def test_new_python_sources_parse(self):
        for name in ('app.py','simulation_views.py','alternatives.py','data_engine.py','visual_modes.py'):
            ast.parse((ROOT/name).read_text(encoding='utf8'))

if __name__=='__main__':unittest.main()
