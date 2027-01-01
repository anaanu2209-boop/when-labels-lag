"""Run and verify this study from a clean checkout with Python 3.9+ and Docker."""
import argparse
import http.client
import json
import math
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]
TOUR = json.loads((ROOT / "tools/tour.json").read_text(encoding="utf-8"))
DEFAULT = TOUR["port"]
SLUG = TOUR["slug"]
DOCS = "https://docs.docker.com/get-docker/"


class SetupError(Exception):
    """Actionable failure for someone running their first experiment."""


def command(args, *, env=None, show=False, timeout=30):
    try:
        result = subprocess.run(args, cwd=ROOT, env=env, check=True, text=True,
                                stdout=None if show else subprocess.PIPE,
                                stderr=None if show else subprocess.PIPE, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        raise SetupError(f"{args[0]} timed out after {timeout}s. Check Docker and retry.") from exc
    except subprocess.CalledProcessError as exc:
        reason = (exc.stderr or "").strip()[-600:]
        raise SetupError(f"{' '.join(args)} exited with {exc.returncode}. {reason}") from exc
    return (result.stdout or "").strip()


def preflight():
    if not shutil.which("docker"):
        raise SetupError(f"Docker CLI missing. Install Docker with Compose, start it and reopen the terminal. {DOCS}")
    try:
        version = command(["docker", "compose", "version", "--short"])
        if "--wait-timeout" not in command(["docker", "compose", "up", "--help"]):
            raise SetupError("This version lacks --wait-timeout.")
    except SetupError as exc:
        raise SetupError(f"Install or update Docker Compose. https://docs.docker.com/compose/install/ {exc}") from exc
    endpoint = os.environ.get("DOCKER_HOST")
    if not endpoint or os.environ.get("DOCKER_CONTEXT"):
        endpoint = command(["docker", "context", "inspect", "--format", "{{.Endpoints.docker.Host}}"])
    if not endpoint.startswith(("unix://", "npipe://")):
        raise SetupError("Choose a local Docker socket or Docker Desktop context. Remote builds are disabled.")
    try:
        engine = command(["docker", "info", "--format", "{{.OSType}}"], timeout=15)
    except SetupError as exc:
        if any(msg in str(exc).lower() for msg in ("permission denied", "operation not permitted", "access is denied")):
            raise SetupError("Docker access denied. Check docker info in your own terminal. "
                             "If that works, allow Docker access in your local agent or run this helper "
                             "in the terminal. Otherwise ask the administrator about socket access.") from exc
        raise SetupError("Docker is unreachable. Open Docker Desktop or start the local engine. "
                         f"Wait for docker info to succeed and retry. Check socket permissions. {exc}") from exc
    if engine != "linux":
        raise SetupError("Select Linux containers in Docker Desktop for this Python image.")
    print(f"Local Docker engine ready. Compose {version}.", flush=True)


def stack(port):
    # A second clone on a different port must never replace the first clone.
    name = TOUR["compose"]
    if port != DEFAULT:
        name += f"-p{port}"
    env = dict(os.environ, STUDY_PORT=str(port))
    base = ["docker", "compose", "-f", "compose.yaml", "-p", name]

    def compose(*args, **opts):
        return command([*base, *args], env=env, **opts)

    return compose


def check_owner(compose):
    ids = compose("ps", "-a", "-q", "app").splitlines()
    for cid in ids:
        label = command(["docker", "inspect", "--format",
                         '{{index .Config.Labels "com.docker.compose.project.working_dir"}}', cid])
        if not label or Path(label).resolve() != ROOT:
            raise SetupError("A different checkout owns this Compose project. Choose another --port "
                             "and use the same port for later commands. The other checkout was left alone.")
    return bool(ids)


def check_port(port):
    with socket.socket() as sock:
        try:
            sock.bind(("127.0.0.1", port))
        except PermissionError as exc:
            raise SetupError("Checking the local port requires permission to bind a loopback socket. "
                             "Run this helper in a terminal with local network access.") from exc
        except OSError as exc:
            raise SetupError(f"Loopback port {port} is unavailable. Retry with --port and a free port.") from exc


def fetch(port, path):
    # Send requests to loopback only, ignoring system proxies and redirects.
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    try:
        conn.request("GET", path)
        response = conn.getresponse()
        if response.status != 200:
            raise SetupError(f"{path} returned HTTP {response.status}.")
        return response.read().decode("utf-8")
    finally:
        conn.close()


def check_case(payload, case):
    if payload.get("project") != SLUG or not payload.get("rows"):
        raise SetupError("The endpoint returned an unexpected project or no rows.")
    for key, selected in case["controls"].items():
        if payload["parameters"].get(key) != selected:
            raise SetupError(f"Control {key} was not applied.")
    results = []
    for path, expected in case["expect"].items():
        value = payload
        for part in path.split("."):
            value = value[int(part)] if isinstance(value, list) else value[part]
        equal = (math.isclose(value, expected, rel_tol=1e-7, abs_tol=1e-8)
                 if isinstance(expected, float) else value == expected)
        if not equal:
            raise SetupError(f"{case['name']} / {path} returned {value!r}, expected {expected!r}. "
                             "Check the snapshot and analysis before interpreting this result.")
        results.append(f"{path} = {value:.6g}" if isinstance(value, float) else f"{path} = {value}")
    return ", ".join(results)


def verify(port):
    url = f"http://127.0.0.1:{port}"
    if json.loads(fetch(port, "/health")).get("ok") is not True:
        raise SetupError("The health endpoint did not report success.")
    pages = ["idea", "poc", "thesis", "references", "knowledge", "future"]
    for route in ["/", "/map"] + [f"/{SLUG}/{p}" for p in pages]:
        if '<main id="app">' not in fetch(port, route):
            raise SetupError(f"Missing study page at {route}.")
    if TOUR["title"] not in fetch(port, "/app.js") or not fetch(port, "/style.css"):
        raise SetupError("Unexpected user interface assets.")
    print(f"\n{TOUR['title']} | {url}/{SLUG}/poc")
    for case in TOUR["cases"]:
        query = urlencode(case["controls"])
        suffix = "?" + query if query else ""
        data = json.loads(fetch(port, f"/api/{SLUG}" + suffix))
        stats = check_case(data, case)
        print(f"{case['name']}  {url}/{SLUG}/poc{suffix}\n  {stats}")
    print("Verified health, eight page routes, assets and all guided API results.")
    print(f"Map  {url}/map\nResearch  {url}/{SLUG}/knowledge\nSources  {url}/{SLUG}/references")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=DEFAULT, help="Use a free loopback port for this checkout")
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--check", action="store_true", help="Check prerequisites without starting a service")
    actions.add_argument("--verify", action="store_true", help="Test an existing deployment without rebuilding")
    actions.add_argument("--stop", action="store_true", help="Stop this checkout's service and remove its container")
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error("Use a port between 1024 and 65535.")
    preflight()
    compose = stack(args.port)
    exists = check_owner(compose)
    if args.stop:
        if exists:
            compose("down", show=True, timeout=120)
        else:
            print("This checkout has no container at that port.")
        return
    if not exists:
        if args.verify:
            raise SetupError("Start the study first by running this command without --verify.")
        check_port(args.port)
    if args.check:
        print(f"Ready to start {TOUR['title']} on 127.0.0.1:{args.port}.")
        return
    if not args.verify:
        compose("up", "--build", "-d", "--wait", "--wait-timeout", "120", show=True, timeout=1200)
    binding = compose("port", "app", "8000")
    if binding != f"127.0.0.1:{args.port}":
        raise SetupError(f"Unexpected binding {binding!r}. Check compose.yaml and the selected port.")
    compose("exec", "-T", "app", "python", "-m", "unittest", "-v", show=True, timeout=180)
    verify(args.port)
    extra = f" --port {args.port}" if args.port != DEFAULT else ""
    print(f"Stop with {Path(sys.executable).name} tools/setup.py --stop{extra}")


if __name__ == "__main__":
    try:
        main()
    except (SetupError, OSError, http.client.HTTPException, ValueError, KeyError, IndexError, TypeError) as exc:
        sys.exit(f"Setup incomplete. {exc}")
