# Intentional false-green: vacuous assert for H03-02 gate fixture.


def test_vacuous() -> None:
    assert True  # must hard-fail dv_hygiene
