from streamlit.testing.v1 import AppTest


def test_navigation():
    app = AppTest.from_file("../app.py", default_timeout=15).run()
    assert not app.exception
    for name in app.selectbox[0].options[1:]:
        app.selectbox[0].select(name).run()
        assert not app.exception and app.title[0].value == name
        app.button[0].click().run()
        assert not app.exception


def test_workflows():
    for index in range(1, 4):
        app = AppTest.from_file("../app.py", default_timeout=30).run()
        app.selectbox[0].select(app.selectbox[0].options[index]).run()
        files = [("first.csv", b"id,value\n001, A ", "text/csv")]
        if index != 2:
            files.append(("second.csv", b"id,value\n001,B", "text/csv"))
        app.file_uploader[0].set_value(files).run()
        assert not app.exception
        app.button[-1].click().run()
        assert not app.exception and not app.error
        if index == 3:
            app.multiselect[-1].select("id").run()
        if index != 1:
            assert app.button[-1].label == "Preview changes"
            app.button[-1].click().run()
        assert app.button[-1].label == "Process"
        app.button[-1].click().run()
        assert not app.exception and not app.error
        result = app.session_state["result"]
        assert result.artifacts[0].path.exists()
        app.button[0].click().run()
        assert not result.artifacts[0].path.exists()
