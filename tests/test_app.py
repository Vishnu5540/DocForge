from streamlit.testing.v1 import AppTest


def test_navigation():
    app = AppTest.from_file("../app.py", default_timeout=15).run()
    assert not app.exception
    for name in app.selectbox[0].options[1:]:
        app.selectbox[0].select(name).run()
        assert not app.exception and app.title[0].value == name
        app.button[0].click().run()
        assert not app.exception
