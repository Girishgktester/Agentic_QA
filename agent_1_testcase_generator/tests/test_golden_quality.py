import pytest

from agent_1_testcase_generator.schemas.test_case import TestCases as CasesModel


GOLDEN_CASES = [
    {
        "name": "valid_login",
        "requirement": "A valid username and password should navigate to the dashboard.",
        "expected_terms": ["valid username", "valid password", "dashboard"],
        "test_case": {
            "test_case_id": "TC001",
            "title": "Valid login reaches dashboard",
            "test_data": {"username": "Admin", "password": "admin123"},
            "steps": [
                "Open the login page",
                "Enter a valid username",
                "Enter a valid password",
                "Click Login",
            ],
            "expected_result": "The dashboard is displayed.",
            "actual_result": "",
        },
    },
    {
        "name": "invalid_login",
        "requirement": "Invalid credentials should display an error message.",
        "expected_terms": ["invalid credentials", "error message"],
        "test_case": {
            "test_case_id": "TC002",
            "title": "Invalid login displays an error",
            "test_data": {"username": "invalid", "password": "invalid"},
            "steps": [
                "Open the login page",
                "Enter invalid credentials",
                "Click Login",
            ],
            "expected_result": "An error message is displayed.",
            "actual_result": "",
        },
    },
    {
        "name": "password_reset",
        "requirement": "Selecting Forgot Password should navigate to the password reset page.",
        "expected_terms": ["forgot password", "password reset page"],
        "test_case": {
            "test_case_id": "TC003",
            "title": "Forgot Password opens reset page",
            "test_data": {},
            "steps": [
                "Open the login page",
                "Select Forgot Password",
            ],
            "expected_result": "The password reset page is displayed.",
            "actual_result": "",
        },
    },
    {
        "name": "required_email",
        "requirement": "Submitting an empty email should show a required-field message.",
        "expected_terms": ["empty email", "required-field message"],
        "test_case": {
            "test_case_id": "TC004",
            "title": "Empty email is rejected",
            "test_data": {"email": ""},
            "steps": [
                "Open the registration form",
                "Leave the email field empty",
                "Submit the form",
            ],
            "expected_result": "A required-field message is shown for email.",
            "actual_result": "",
        },
    },
    {
        "name": "session_timeout",
        "requirement": "After session timeout, the user should be redirected to the login page.",
        "expected_terms": ["session timeout", "login page"],
        "test_case": {
            "test_case_id": "TC005",
            "title": "Session timeout redirects to login",
            "test_data": {},
            "steps": [
                "Sign in to the application",
                "Allow the session to expire",
            ],
            "expected_result": "The user is redirected to the login page.",
            "actual_result": "",
        },
    },
]


@pytest.mark.parametrize("golden_case", GOLDEN_CASES, ids=lambda case: case["name"])
def test_golden_test_case_quality_properties(golden_case):
    test_cases = CasesModel(test_cases=[golden_case["test_case"]])
    test_case = test_cases.test_cases[0]
    searchable_output = " ".join(
        [test_case.title, *test_case.steps, test_case.expected_result]
    ).lower()

    assert all(term in searchable_output for term in golden_case["expected_terms"])
    assert all(step.strip() for step in test_case.steps)
    assert test_case.expected_result.strip()
    assert test_case.actual_result == ""
