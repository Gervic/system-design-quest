from app.core.openapi_contract import OPENAPI_PATH, build_openapi, dump


def test_published_openapi_matches_the_app():
    assert OPENAPI_PATH.read_text(encoding="utf-8") == dump(build_openapi()), (
        "packages/contracts/openapi.json is stale: run `python scripts/export_openapi.py` in apps/api, "
        "then `npm run generate:types` in apps/web"
    )


def test_openapi_has_no_server_specific_or_secret_content():
    text = OPENAPI_PATH.read_text(encoding="utf-8")
    assert "SECRET_KEY" not in text and "sk-ant" not in text
