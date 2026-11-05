"""
Browser tests for the React app (Playwright).

What is faked, and why:
  - Google sign-in: the real button needs a Google account and network access,
    so the Google script is replaced with a tiny stub that renders a button and
    hands the app a fake sign-in token. The app's own login code still runs.
  - The backend: /query, /notes and /recommendations are answered by the tests,
    so no API server, Groq key or ChromaDB is needed.
  - Every other external request is blocked, so the tests behave the same
    online and offline.

The Vite dev server is started automatically if it is not already running
(needs `npm install` once inside frontend/).
"""
import base64
import copy
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import time
from pathlib import Path

import pytest
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.ui

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
PORT = 5173

QUESTION = "What does the Gita say about performing duty without attachment?"

QUERY_RESPONSE = {
    "query_id": "11111111-2222-3333-4444-555555555555",
    "query": QUESTION,
    "answer": "Perform your duty without clinging to its results (BG 2:47).",
    "cited_verses": ["BG_CH2_V47"],
    "retrieved_verses": [
        {
            "verse_id": "BG_CH2_V47",
            "chapter": 2,
            "verse": 47,
            "sanskrit_raw": "कर्मण्येवाधिकारस्ते",
            "iast": "karmaṇy evādhikāras te",
            "english_gloss": "You have a right to action alone, never to its fruits.",
            "similarity_score": 0.912,
            "rerank_score": 6.5,
        },
        {
            "verse_id": "BG_CH3_V19",
            "chapter": 3,
            "verse": 19,
            "sanskrit_raw": "तस्मादसक्तः सततं",
            "iast": "tasmād asaktaḥ satataṁ",
            "english_gloss": "Therefore act without attachment and reach the highest.",
            "similarity_score": 0.871,
            "rerank_score": 4.2,
        },
    ],
    "ragas_scores": {"faithfulness": 0.912, "answer_relevancy": 0.846, "context_recall": None},
    "arr_triggered": False,
    "arr_expanded_k": 0,
    "passes": 1,
    "prompt_tokens": 812,
    "completion_tokens": 143,
    "latency_ms": 1234,
    "timestamp": "2026-11-03T10:00:00Z",
}

# A stand-in for Google's sign-in script (https://accounts.google.com/gsi/client).
GOOGLE_SIGNIN_STUB = """
window.google = { accounts: { id: {
  initialize: function (config) { window.__gsiCallback = config.callback; },
  renderButton: function (element) {
    element.innerHTML = '<button id="fake-google-signin" type="button">Sign in with Google</button>';
    document.getElementById('fake-google-signin').onclick = function () {
      window.__gsiCallback({ credential: window.__TEST_CREDENTIAL__ });
    };
  },
  disableAutoSelect: function () {}
}}};
"""


# ── Dev server ───────────────────────────────────────────────────────────────

def _port_is_open() -> bool:
    try:
        with socket.create_connection(("localhost", PORT), timeout=1):
            return True
    except OSError:
        return False


def _stop(process: subprocess.Popen) -> None:
    if process.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"], capture_output=True)
        return
    os.killpg(os.getpgid(process.pid), signal.SIGTERM)
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        os.killpg(os.getpgid(process.pid), signal.SIGKILL)


@pytest.fixture(scope="module", autouse=True)
def frontend_server():
    """Make sure the Vite dev server is running; start it if it is not."""
    if _port_is_open():
        yield  # already running (for example you started `npm run dev` yourself)
        return

    npm = shutil.which("npm")
    if not npm:
        pytest.skip("npm was not found, so the frontend cannot be started")
    if not (FRONTEND_DIR / "node_modules").exists():
        pytest.skip("Frontend dependencies are missing. Run: cd frontend && npm install")

    process = subprocess.Popen(
        [npm, "run", "dev", "--", "--port", str(PORT), "--strictPort"],
        cwd=FRONTEND_DIR,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=(os.name != "nt"),
    )
    try:
        deadline = time.time() + 60
        while not _port_is_open():
            if process.poll() is not None:
                pytest.fail("The Vite dev server exited during startup. Try `npm run dev` in frontend/ to see why.")
            if time.time() > deadline:
                pytest.fail("The Vite dev server did not start within 60 seconds")
            time.sleep(0.5)
        yield
    finally:
        _stop(process)


# ── Helpers ──────────────────────────────────────────────────────────────────

def fake_google_credential(name="Test User", given_name="Test", email="test.user@example.com") -> str:
    payload = json.dumps({"name": name, "given_name": given_name, "email": email, "picture": ""})
    body = base64.b64encode(payload.encode()).decode().rstrip("=")
    return f"header.{body}.signature"


def query_response(**overrides) -> dict:
    data = copy.deepcopy(QUERY_RESPONSE)
    data.update(overrides)
    return data


def mock_query(page: Page, response=None, status=200):
    body = QUERY_RESPONSE if response is None else response
    page.route("**/query", lambda route: route.fulfill(status=status, json=body))


@pytest.fixture
def app(page: Page) -> Page:
    """The app's login page, with Google sign-in and the backend faked."""
    page.add_init_script(f"window.__TEST_CREDENTIAL__ = {json.dumps(fake_google_credential())};")

    # Lowest priority first: block everything that is not local, then add the exceptions.
    page.route(re.compile(r"^https?://(?!localhost|127\.0\.0\.1)"), lambda route: route.abort())
    page.route(
        "https://accounts.google.com/gsi/client",
        lambda route: route.fulfill(status=200, content_type="application/javascript", body=GOOGLE_SIGNIN_STUB),
    )
    page.route("**/notes/**", lambda route: route.fulfill(json=[]))
    page.route("**/recommendations", lambda route: route.fulfill(json=[]))

    page.goto("/", wait_until="domcontentloaded")
    return page


def sign_in(page: Page) -> None:
    page.get_by_role("button", name="Sign in with Google").click()
    expect(page.get_by_text("Welcome back")).to_be_visible()


def enter_oracle(page: Page) -> None:
    page.get_by_role("button", name=re.compile("Enter the Gita Oracle")).click()
    expect(question_box(page)).to_be_visible()


def question_box(page: Page):
    return page.get_by_placeholder(re.compile("Ask a philosophical question"))


def ask(page: Page, question: str = QUESTION) -> None:
    question_box(page).fill(question)
    page.get_by_role("button", name="Ask Gita").click()


def open_app(page: Page) -> None:
    sign_in(page)
    enter_oracle(page)


# ── Login and dashboard ──────────────────────────────────────────────────────

def test_login_page_shows_the_product_and_a_sign_in_button(app):
    expect(app.get_by_role("heading", name="SCRPQA")).to_be_visible()
    expect(app.get_by_text("700 Shlokas")).to_be_visible()
    expect(app.get_by_text("RAGAS Eval")).to_be_visible()
    expect(app.get_by_role("button", name="Sign in with Google")).to_be_visible()


def test_signing_in_opens_the_dashboard_for_that_user(app):
    sign_in(app)

    expect(app.get_by_role("heading", name=re.compile(r"^Test"))).to_be_visible()
    expect(app.get_by_text("test.user@example.com")).to_be_visible()
    expect(app.get_by_text("Queries Asked")).to_be_visible()
    expect(app.get_by_role("button", name=re.compile("Enter the Gita Oracle"))).to_be_visible()


def test_signing_out_returns_to_the_login_page(app):
    sign_in(app)
    app.get_by_role("button", name="Sign out").click()

    expect(app.get_by_role("button", name="Sign in with Google")).to_be_visible()


# ── Asking questions ─────────────────────────────────────────────────────────

def test_ask_button_stays_disabled_until_a_question_is_typed(app):
    open_app(app)
    ask_button = app.get_by_role("button", name="Ask Gita")

    expect(ask_button).to_be_disabled()
    question_box(app).fill("   ")
    expect(ask_button).to_be_disabled()
    question_box(app).fill(QUESTION)
    expect(ask_button).to_be_enabled()


def test_example_question_chip_fills_the_question_box(app):
    open_app(app)

    app.get_by_role("button", name=re.compile("^What does the Gita say about performing")).click()

    expect(question_box(app)).to_have_value(
        "What does the Gita say about performing duty without attachment to results?"
    )


def test_asking_a_question_shows_the_answer_scores_and_verses(app):
    mock_query(app)
    open_app(app)

    with app.expect_request("**/query") as request_info:
        ask(app)

    assert request_info.value.post_data_json == {"query": QUESTION, "top_k": 5, "use_arr": True}

    expect(app.get_by_text("Perform your duty without clinging to its results")).to_be_visible()
    expect(app.get_by_text("RAGAS Scores")).to_be_visible()
    expect(app.get_by_text("0.912", exact=True)).to_be_visible()       # faithfulness
    expect(app.get_by_text("0.846", exact=True)).to_be_visible()       # answer relevancy
    expect(app.get_by_text("Retrieved Verses (2)")).to_be_visible()
    expect(app.get_by_text("BG 2:47", exact=True).first).to_be_visible()
    expect(app.get_by_text("You have a right to action alone")).to_be_visible()
    expect(app.get_by_text("Latency:")).to_contain_text("1234ms")


def test_top_k_and_arr_settings_are_sent_with_the_question(app):
    mock_query(app)
    open_app(app)

    app.get_by_label(re.compile("Top-K verses")).fill("8")
    app.get_by_label("Adaptive Re-Retrieval (ARR)").uncheck()
    with app.expect_request("**/query") as request_info:
        ask(app)

    assert request_info.value.post_data_json == {"query": QUESTION, "top_k": 8, "use_arr": False}


def test_a_triggered_arr_pass_is_shown_to_the_user(app):
    mock_query(app, query_response(arr_triggered=True, arr_expanded_k=10, passes=2))
    open_app(app)

    ask(app)

    expect(app.get_by_text("ARR triggered", exact=True)).to_be_visible()
    expect(app.get_by_text("2 passes")).to_be_visible()
    expect(app.get_by_text("triggered (k=10)")).to_be_visible()


def test_a_backend_error_is_shown_instead_of_an_answer(app):
    mock_query(app, {"detail": "Pipeline error: Groq is down"}, status=500)
    open_app(app)

    ask(app)

    expect(app.get_by_text("Pipeline error: Groq is down")).to_be_visible()
    expect(app.get_by_text("RAGAS Scores")).to_have_count(0)


# ── Simple mode, notes and history ───────────────────────────────────────────

def test_simple_mode_hides_the_sanskrit(app):
    mock_query(app)
    open_app(app)
    ask(app)
    sanskrit = app.get_by_text("कर्मण्येवाधिकारस्ते")
    expect(sanskrit).to_be_visible()

    app.locator("label", has_text="Simple Mode").locator("div").first.click()

    expect(app.get_by_text("Simple Mode is on")).to_be_visible()
    expect(sanskrit).to_have_count(0)
    expect(app.get_by_text("You have a right to action alone")).to_be_visible()   # English stays


def test_a_note_can_be_added_to_a_verse(app):
    def create_note(route):
        body = route.request.post_data_json
        route.fulfill(json={**body, "note_id": "note-1", "created_at": "2026-11-03T10:00:00Z"})

    app.route("**/notes", create_note)
    mock_query(app)
    open_app(app)
    ask(app)

    app.get_by_role("button", name="✎ Add note").first.click()
    app.get_by_placeholder("Write your reflection on this verse...").fill("Revise before the interview")
    app.get_by_role("button", name="Save").click()

    expect(app.get_by_text("Revise before the interview")).to_be_visible()
    expect(app.get_by_role("button", name="✎ 1 note")).to_be_visible()


def test_the_question_appears_in_the_dashboard_history(app):
    mock_query(app)
    open_app(app)
    ask(app)
    expect(app.get_by_text("RAGAS Scores")).to_be_visible()

    app.get_by_role("button", name="Dashboard").click()

    expect(app.get_by_role("button", name="Queries (1)")).to_be_visible()
    expect(app.get_by_text("What does the Gita say about performing duty")).to_be_visible()
