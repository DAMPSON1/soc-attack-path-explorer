"""Run via python -m unittest discover -s tests -v."""
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from data_import import prepare_input, ImportValidationError, generic_to_zip, inspect_bloodhound
from data_engine import load_data, candidates, analyze, graph_after_removal
from visual_modes import containment_graph
ROOT=Path(__file__).resolve().parents[1]

class DataImportTests(unittest.TestCase):
    def test_sample_bloodhound_valid(self):
        result=inspect_bloodhound(ROOT/'ad_sampledata.zip')
        self.assertEqual(result['objects'],1718)
        self.assertGreater(result['relationship_entries'],10000)
    def test_generic_import_has_valid_paths_and_containment(self):
        doc=json.loads((ROOT/'import_examples/generic_company_demo.json').read_text(encoding='utf-8'))
        with tempfile.TemporaryDirectory() as temp:
            out=Path(temp)/'normalized.zip'
            preview=generic_to_zip(doc,out)
            data=load_data(out)
            self.assertEqual(preview['objects'],8)
            self.assertEqual(preview['relationship_entries'],12)
            self.assertEqual(len(data['objects']),8)
            self.assertEqual(data['graph'].number_of_edges(),5)
            users,targets=candidates(data)
            self.assertEqual(len(users),3)
            self.assertEqual(len(targets),1)
            target=targets[0][0]
            self.assertEqual(analyze(data,['U1'],target)['U1'][0],['U1','G1','G2'])
            self.assertEqual(analyze(data,['U2'],target)['U2'][0],['U2','G2'])
            self.assertEqual(analyze(data,['U3'],target)['U3'],[])
            org=containment_graph(out,data['objects'])
            self.assertTrue(org.has_edge('D1','OU1'))
            self.assertTrue(org.has_edge('OU1','U1'))
            rid=next(e['record_id'] for e in data['edges'] if e['source']=='G1' and e['target']=='G2')
            self.assertFalse(graph_after_removal(data,rid).has_edge('G1','G2'))
            self.assertEqual(analyze(data,['U1'],target,rid)['U1'],[])
            self.assertTrue(analyze(data,['U2'],target,rid)['U2'])
    def test_missing_reference_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ImportValidationError,'missing object'):
                prepare_input(ROOT/'import_examples/invalid_missing_object.json',Path(temp)/'no.zip')
    def test_invalid_json_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)/'bad.json';p.write_text('{ not valid }')
            with self.assertRaises(ImportValidationError):prepare_input(p,Path(temp)/'out.zip')
    def test_unknown_relationship_retained_but_not_traversed(self):
        from permission_guide import catalog, entry
        doc=json.loads((ROOT/'import_examples/generic_company_demo.json').read_text())
        doc['relationships'][0]['type']='UnknownDirectoryRight'
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'unknown.zip'
            generic_to_zip(doc,path)
            data=load_data(path)
            self.assertIn('UnknownDirectoryRight',catalog(data))
            self.assertEqual(entry('UnknownDirectoryRight',data)['status'],'needs_definition')
            self.assertTrue(any(e['relation']=='UnknownDirectoryRight' for e in data['edges']))
            unknown=next(e for e in data['edges'] if e['relation']=='UnknownDirectoryRight')
            self.assertFalse(data['graph'].has_edge(unknown['source'],unknown['target']))
        doc['relationships'][0]['type']='<script>alert(1)</script>'
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ImportValidationError,'Unsupported relation name'):
                generic_to_zip(doc,Path(temp)/'unsafe.zip')
    def test_duplicate_ids_rejected(self):
        doc=json.loads((ROOT/'import_examples/generic_company_demo.json').read_text())
        doc['objects'].append(doc['objects'][0].copy())
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ImportValidationError,'Duplicate object'):
                generic_to_zip(doc,Path(temp)/'no.zip')
    def test_zip_path_traversal_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)/'bad.zip'
            with zipfile.ZipFile(p,'w') as z:z.writestr('../escape.json','{}')
            with self.assertRaisesRegex(ImportValidationError,'unsafe file paths'):
                inspect_bloodhound(p)
    def test_generic_source_unmodified(self):
        original=ROOT/'import_examples/generic_company_demo.json'
        before=original.read_bytes()
        with tempfile.TemporaryDirectory() as temp:
            prepare_input(original,Path(temp)/'out.zip')
        self.assertEqual(original.read_bytes(),before)
    def test_single_bloodhound_json_rejected_with_guidance(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)/'single.json';p.write_text(json.dumps({'meta':{'type':'users'},'data':[]}))
            with self.assertRaisesRegex(ImportValidationError,'ZIP'):
                prepare_input(p,Path(temp)/'out.zip')
    def test_generic_raw_users_groups_shape(self):
        doc={'users':[{'id':'A','name':'a@T','domain':'T'}],
             'groups':[{'id':'B','name':'DOMAIN ADMINS@T','domain':'T'}],
             'relationships':[{'source':'A','target':'B','type':'MemberOf'}]}
        with tempfile.TemporaryDirectory() as temp:
            out=Path(temp)/'out.zip';generic_to_zip(doc,out)
            users,targets=candidates(load_data(out))
            self.assertEqual((len(users),len(targets)),(1,1))

class MalformedArchiveTests(unittest.TestCase):
    def test_damaged_zip_rejected_cleanly(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'broken.zip'
            path.write_bytes(b'not a zip archive')
            with self.assertRaises(ImportValidationError):inspect_bloodhound(path)
