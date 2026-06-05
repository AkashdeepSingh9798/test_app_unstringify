from flask import Flask, jsonify, render_template, request
import json
import urllib.parse

app = Flask(__name__)


def _parse_json_maybe(value: str):
    try:
        return json.loads(value)
    except Exception:
        return None


def _json_response(ok: bool, result: str = "", error: str = ""):
    return jsonify({"ok": ok, "result": result, "error": error})


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/stringify")
def stringify():
    payload = request.get_json(silent=True) or {}
    raw = (payload.get("input") or "").strip()
    if raw == "":
        return _json_response(False, error="Input is empty.")

    parsed = _parse_json_maybe(raw)
    if parsed is not None:
        try:
            return _json_response(True, result=json.dumps(parsed, separators=(",", ":"), ensure_ascii=False))
        except Exception as exc:
            return _json_response(False, error=f"Failed to stringify JSON: {exc}")

    # Treat as plain string if it is not valid JSON
    try:
        return _json_response(True, result=json.dumps(raw, ensure_ascii=False))
    except Exception as exc:
        return _json_response(False, error=f"Failed to stringify text: {exc}")


@app.post("/api/unstringify")
def unstringify():
    payload = request.get_json(silent=True) or {}
    raw = (payload.get("input") or "").strip()
    if raw == "":
        return _json_response(False, error="Input is empty.")

    parsed = _parse_json_maybe(raw)
    if parsed is None:
        return _json_response(False, error="Input is not valid JSON.")
    try:
        pretty = json.dumps(parsed, indent=2, ensure_ascii=False)
        return _json_response(True, result=pretty)
    except Exception as exc:
        return _json_response(False, error=f"Failed to unstringify JSON: {exc}")


@app.post("/api/derive")
def derive():
    payload = request.get_json(silent=True) or {}
    raw = (payload.get("input") or "").strip()
    if raw == "":
        return _json_response(False, error="Input is empty.")

    parsed = _parse_json_maybe(raw)
    if isinstance(parsed, dict):
        try:
            query = urllib.parse.urlencode(parsed, doseq=True)
            return _json_response(True, result=query)
        except Exception as exc:
            return _json_response(False, error=f"Failed to derive query string: {exc}")

    # If input looks like a query string, convert to JSON object
    try:
        pairs = urllib.parse.parse_qs(raw, keep_blank_values=True)
        if not pairs:
            return _json_response(False, error="Provide a JSON object or a query string.")
        normalized = {k: v if len(v) != 1 else v[0] for k, v in pairs.items()}
        pretty = json.dumps(normalized, indent=2, ensure_ascii=False)
        return _json_response(True, result=pretty)
    except Exception as exc:
        return _json_response(False, error=f"Failed to derive JSON from query: {exc}")


if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=False)
