import json

import pytest

from agent_1_testcase_generator.nodes.save import save_test_cases


class TestSaveNode:
    def test_save_test_cases_writes_valid_json(self, tmp_path):
        output_file = tmp_path / "test_cases.json"
        test_cases = json.dumps({"test_cases": [{"test_case_id": "TC001"}]})

        result = save_test_cases(
            {"output_file": str(output_file), "test_cases": test_cases}
        )

        print(f"Saved test cases result: {result}")

        assert result == {"output_file": str(output_file)}
        assert output_file.read_text(encoding="utf-8") == test_cases

    def test_save_test_cases_creates_output_directory(self, tmp_path):
        output_file = tmp_path / "nested" / "output" / "test_cases.json"
        test_cases = '{"test_cases": []}'

        save_test_cases(
            {"output_file": str(output_file), "test_cases": test_cases}
        )

        assert output_file.parent.is_dir()
        assert output_file.read_text(encoding="utf-8") == test_cases

    def test_save_test_cases_raises_for_invalid_json(self, tmp_path):
        output_file = tmp_path / "test_cases.json"

        with pytest.raises(json.JSONDecodeError):
            save_test_cases(
                {
                    "output_file": str(output_file),
                    "test_cases": '{"test_cases": [',
                }
            )

        assert not output_file.exists()

    def test_save_test_cases_propagates_file_writing_failure(
        self, tmp_path, monkeypatch
    ):
        output_file = tmp_path / "test_cases.json"

        def raise_write_error(path, content, encoding):
            raise OSError("write failed")

        monkeypatch.setattr(
            "agent_1_testcase_generator.nodes.save.Path.write_text",
            raise_write_error,
        )

        with pytest.raises(OSError, match="write failed"):
            save_test_cases(
                {
                    "output_file": str(output_file),
                    "test_cases": '{"test_cases": []}',
                }
            )
