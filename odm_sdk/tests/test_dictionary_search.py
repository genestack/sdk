import unittest
from unittest import mock

from odm_sdk import FilesUtil, GenestackException
from odm_sdk.scripts.metainfo_templates.importers import TemplateImporter, dictionary_search
from odm_sdk.scripts.metainfo_templates.importers.dictionary_search import DictionarySearch


def search_response(*accessions):
    return {'count': len(accessions), 'files': [{'accessions': [a]} for a in accessions]}


class FakeTime(object):
    """
    Stands in for the ``time`` module: ``sleep`` moves the clock and returns at once.
    """

    def __init__(self):
        self.now = 0

    def monotonic(self):
        return self.now

    def sleep(self, seconds):
        self.now += seconds


class DictionarySearchTest(unittest.TestCase):

    def setUp(self):
        self.search = DictionarySearch(mock.Mock())
        self.time = FakeTime()
        patcher = mock.patch.object(dictionary_search, 'time', self.time)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_finds_the_dictionary_by_name_without_a_folder(self):
        with mock.patch.object(FilesUtil, 'search_files', return_value=search_response('GSF1')) as m:
            self.assertEqual('GSF1', self.search.find_dictionary(None, 'Sex'))
        m.assert_called_once_with(
            search_string='Sex',
            parameters={'type': FilesUtil.DICTIONARY_FILE, 'name': 'Sex', 'obsolete': 'false'})

    def test_waits_for_a_new_dictionary_to_become_searchable(self):
        responses = [search_response(), search_response(), search_response('GSF1')]
        with mock.patch.object(FilesUtil, 'search_files', side_effect=responses):
            self.assertEqual('GSF1', self.search.find_dictionary(None, 'Sex'))

    def test_the_template_import_reports_an_unknown_name_after_the_timeout(self):
        with mock.patch.object(TemplateImporter, '_get_import_template_folder'):
            importer = TemplateImporter(mock.Mock())
        with mock.patch.object(FilesUtil, 'search_files', return_value=search_response()):
            with self.assertRaises(GenestackException) as cm:
                importer._find_dict(None, 'Sex')
        self.assertEqual("Can't find dictionary 'Sex' in 'None'", str(cm.exception))
        self.assertEqual(dictionary_search.SEARCH_TIMEOUT_IN_SECONDS, self.time.now)

    def test_more_than_one_dictionary_with_the_name_is_an_error(self):
        with mock.patch.object(FilesUtil, 'search_files', return_value=search_response('GSF1', 'GSF2')):
            with self.assertRaises(GenestackException) as cm:
                self.search.find_dictionary(None, 'Sex')
        self.assertIn('GSF1, GSF2', str(cm.exception))

    def test_a_path_finds_the_dictionary_in_the_folder(self):
        with mock.patch.object(FilesUtil, 'get_home_folder', return_value='private'), \
                mock.patch.object(FilesUtil, 'get_folder', return_value='GSF9') as get_folder, \
                mock.patch.object(FilesUtil, 'find_file_by_name', return_value='GSF1') as find, \
                mock.patch.object(FilesUtil, 'search_files') as search_files:
            self.assertEqual('GSF1', self.search.find_dictionary('public/Dictionaries', 'Sex'))
        get_folder.assert_called_once_with('public', 'Dictionaries')
        find.assert_called_once_with('Sex', parent='GSF9')
        search_files.assert_not_called()
