import copy
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from src.editorial import EditorialQueue,ReviewError,validate_draft,validate_sources

class EditorialTests(unittest.TestCase):
    def setUp(self):
        self.sources=json.loads((Path(__file__).parents[1]/'examples/source.json').read_text())
        self.title='A reviewed synthetic operations summary';self.body=self.sources[0]['text']
        self.evidence=[{'source_id':'demo-bulletin','quote':self.body}]
        self.queue=EditorialQueue();self.key,_=self.queue.enqueue('Synthetic operations',self.sources)

    def draft(self):self.queue.draft(self.key,self.title,self.body,self.evidence)
    def approved(self):self.draft();self.queue.approve(self.key,'Demo editor')

    def test_duplicate_enqueue(self):
        key,created=self.queue.enqueue('Synthetic operations',self.sources)
        self.assertEqual(self.key,key);self.assertFalse(created)

    def test_source_change_is_a_new_job(self):
        sources=copy.deepcopy(self.sources);sources[0]['text']+=' Revised.'
        key,created=self.queue.enqueue('Synthetic operations',sources)
        self.assertTrue(created);self.assertNotEqual(self.key,key)

    def test_canonical_source_order(self):
        two=self.sources+[{'id':'second','url':'https://example.com/second','text':'Synthetic second source'}]
        key,_=self.queue.enqueue('Demo',two);again,created=self.queue.enqueue('Demo',list(reversed(two)))
        self.assertEqual(key,again);self.assertFalse(created)

    def test_missing_source_rejected(self):
        with self.assertRaises(ReviewError):validate_sources([])

    def test_unsafe_reference_rejected(self):
        for url in ['javascript:alert(1)','http://example.com','https://a:b@example.com/x','https://example.com/\n']:
            sources=copy.deepcopy(self.sources);sources[0]['url']=url
            with self.assertRaises(ReviewError):validate_sources(sources)

    def test_duplicate_source_ids(self):
        with self.assertRaises(ReviewError):validate_sources(self.sources+self.sources)

    def test_unknown_source_reference(self):
        self.evidence[0]['source_id']='unknown'
        with self.assertRaises(ReviewError):self.draft()

    def test_invented_quote_rejected(self):
        self.evidence[0]['quote']='Invented evidence'
        with self.assertRaises(ReviewError):self.draft()

    def test_invented_number_rejected(self):
        self.body+=' The total reached 999.'
        with self.assertRaises(ReviewError):self.draft()

    def test_duplicated_number_requires_support(self):
        self.body+=' Another 24 requests.'
        with self.assertRaises(ReviewError):self.draft()

    def test_duplicate_evidence_not_extra_support(self):
        self.evidence=self.evidence+self.evidence
        with self.assertRaises(ReviewError):self.draft()

    def test_title_size_limits(self):
        for title in ['short','x'*121]:
            self.title=title
            with self.assertRaises(ReviewError):self.draft()

    def test_body_size_limits(self):
        for body in ['short','x'*20001]:
            self.body=body
            with self.assertRaises(ReviewError):self.draft()

    def test_repeated_paragraph_rejected(self):
        self.body=self.body+'\n\n'+self.body
        with self.assertRaises(ReviewError):self.draft()

    def test_export_requires_approval(self):
        self.draft()
        with self.assertRaises(ReviewError):self.queue.export(self.key)

    def test_approve_requires_draft(self):
        with self.assertRaises(ReviewError):self.queue.approve(self.key,'Demo editor')

    def test_empty_reviewer_rejected(self):
        self.draft()
        with self.assertRaises(ReviewError):self.queue.approve(self.key,' ')

    def test_edit_invalidates_approval(self):
        self.approved();self.queue.draft(self.key,self.title,self.body+' Additional context.',self.evidence)
        self.assertEqual(self.queue.get(self.key)['state'],'waiting_review')
        with self.assertRaises(ReviewError):self.queue.export(self.key)

    def test_storage_tampering_invalidates_approval(self):
        self.approved();self.queue.db.execute('UPDATE jobs SET title=? WHERE key=?',('A tampered synthetic title',self.key))
        with self.assertRaises(ReviewError):self.queue.export(self.key)

    def test_html_escaping(self):
        self.body+=' <script>alert("demo")</script>';self.approved();output=self.queue.export(self.key)
        self.assertNotIn('<script>',output);self.assertIn('&lt;script&gt;',output)

    def test_local_export_is_repeatable_and_offline(self):
        self.approved()
        with patch('socket.socket',side_effect=AssertionError('No network')):
            self.assertEqual(self.queue.export(self.key),self.queue.export(self.key))
        self.assertEqual(self.queue.get(self.key)['state'],'exported')

    def test_unknown_job(self):
        with self.assertRaises(ReviewError):self.queue.get('unknown')

    def test_sql_parameter_boundary(self):
        with self.assertRaises(ReviewError):self.queue.get("'; DROP TABLE jobs;--")
        self.assertEqual(self.queue.db.execute('SELECT COUNT(*) FROM jobs').fetchone()[0],1)

if __name__=='__main__':unittest.main()
