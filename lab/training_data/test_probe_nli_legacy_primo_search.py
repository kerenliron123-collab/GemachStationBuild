import unittest
from probe_nli_legacy_primo_search import extract_primo_records


class LegacyPrimoRecordTests(unittest.TestCase):
    def test_extracts_recordid_from_primo_control_path(self):
        payload = {
            "SEGMENTS": {
                "JAGROOT": {
                    "RESULT": {
                        "DOCSET": {
                            "DOC": [{
                                "PrimoNMBib": {
                                    "record": {
                                        "control": {
                                            "recordid": "NNL_ALEPH990019010120205171",
                                            "sourceid": "aleph",
                                            "sourcerecordid": "001901012",
                                        },
                                        "display": {
                                            "title": ["The Jerusalem Talmud"]
                                        },
                                    }
                                }
                            }]
                        }
                    }
                }
            }
        }
        result = extract_primo_records(payload)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["primo_recordid"], "NNL_ALEPH990019010120205171")
        self.assertEqual(result[0]["title"], "The Jerusalem Talmud")

    def test_deduplicates_duplicate_record_objects(self):
        control = {"recordid": "NNL_ALEPH123", "sourceid": "aleph"}
        record = {"control": control, "display": {"title": ["Example"]}}
        result = extract_primo_records({"DOCSET": {"DOC": [{"PrimoNMBib": {"record": record}}, {"PrimoNMBib": {"record": record}}]}})
        self.assertEqual(len(result), 1)

    def test_ignores_objects_without_recordid(self):
        self.assertEqual(extract_primo_records({"DOCSET": {"DOC": [{"PrimoNMBib": {"record": {"display": {"title": "Missing"}}}}]}}), [])


if __name__ == "__main__":
    unittest.main()
