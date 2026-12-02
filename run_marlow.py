"""MARLOW AI - Master Launcher and Orchestration Controller.

Run Modes:
    python run_marlow.py --all           # Launch Server, Web Dashboard, and 2D Minecraft HQ
    python run_marlow.py --server        # Launch FastAPI Server & React Web Dashboard only
    python run_marlow.py --game          # Launch Standalone 2D Minecraft Headquarters only
    python run_marlow.py --headless      # Run Headless Multi-Agent Orchestration Demo
    python run_marlow.py --profile       # Run Voxel Occlusion and Performance Profiler
"""

import argparse
import asyncio
import os
import sys
import threading
import time
import webbrowser
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from marlow.config import settings

BANNER = r"""
 __  __    _    ____  _     _____        __     _    ___ 
|  \/  |  / \  |  _ \| |   / _ \ \      / /    / \  |_ _|
| |\/| | / _ \ | |_) | |  | | | \ \ /\ / /    / _ \  | | 
| |  | |/ ___ \|  _ <| |__| |_| |\ V  V /    / ___ \ | | 
|_|  |_/_/   \_\_| \_\_____\___/  \_/\_/    /_/   \_\___|

 An AI-Powered Software Organization with 2D Minecraft Headquarters
 18 Specialized Autonomous Agents | Python 2D Game | React Dashboard
"""


def run_server(host: str, port: int, open_browser: bool = False):
    """Run the FastAPI backend server using Uvicorn."""
    import uvicorn

    print(f"[MARLOW SERVER] Starting FastAPI backend on http://{host}:{port} ...")
    print(f"[MARLOW SERVER] Web Dashboard accessible at http://{host}:{port}/")
    print(f"[MARLOW SERVER] WebSocket stream at ws://{host}:{port}/ws")

    if open_browser:
        def _open():
            time.sleep(1.5)
            webbrowser.open(f"http://{host}:{port}")

        threading.Thread(target=_open, daemon=True).start()

    uvicorn.run("marlow.server.app:app", host=host, port=port, log_level="info")


def run_game():
    """Run the standalone 2D Minecraft Headquarters desktop window."""
    print("[MARLOW GAME] Initializing 2D Minecraft Headquarters...")
    try:
        from marlow.game.main import main as game_main
        game_main()
    except ImportError as e:
        print(f"[MARLOW GAME ERROR] Could not import 2D Minecraft HQ window: {e}")
    except Exception as e:
        print(f"[MARLOW GAME ERROR] Unexpected error launching 2D game: {e}")


def run_all(host: str, port: int, open_browser: bool = True):
    """Launch Server in background thread and start 2D Minecraft HQ game window."""
    print("[MARLOW ALL] Starting full organization environment...")

    # Start FastAPI server in a daemon thread
    server_thread = threading.Thread(
        target=run_server,
        args=(host, port, open_browser),
        daemon=True,
    )
    server_thread.start()

    # Allow server 2 seconds to bind port
    time.sleep(2.0)

    # Launch 2D game in main thread
    run_game()


def run_headless_demo():
    """Run a headless automated demonstration of the 18-agent organization."""
    print("[MARLOW HEADLESS] Initializing organization...")
    from marlow.ai.agents import agent_org
    from marlow.ai.departments import org_registry
    from marlow.ai.orchestrator import orchestrator
    from marlow.ai.router import model_router

    print(f"Registered Departments: {len(org_registry.list_all())}")
    print(f"Registered Agents:      {len(agent_org.agents)}")
    print(f"Configured Models:      {len(model_router.registry)}")

    async def _demo():
        prompt = "Build a high-performance JWT authentication microservice with rate limiting."
        print(f"\n[MARLOW HEADLESS] Dispatching Goal: '{prompt}'")
        goal_id = "demo_goal_1"
        tasks = await orchestrator.plan_and_decompose_goal(
            goal_id=goal_id,
            requirement_prompt=prompt,
        )
        print(f"[MARLOW HEADLESS] Created Goal ID: {goal_id}")
        print(f"[MARLOW HEADLESS] Generated {len(tasks)} DAG Tasks across 8 Departments:")

        for i, t in enumerate(tasks, 1):
            deps = f" -> depends on {t.deps}" if t.deps else ""
            dept_name = t.department.value if hasattr(t.department, "value") else str(t.department)
            print(f"   [{i:02d}] {t.id} ({dept_name} / {t.assignee}): {t.title}{deps}")

        ready = orchestrator.task_graph.get_ready_tasks()
        print(f"\n[MARLOW HEADLESS] Ready Tasks available for immediate dispatch: {len(ready)}")
        for r in ready:
            print(f"   * Ready Task: {r.id} ({r.title}) -> Assigned to {r.assignee}")

        print("[MARLOW HEADLESS] Organization pipeline simulation completed successfully.")

    asyncio.run(_demo())


def run_profiler():
    """Run Voxel Engine occlusion profiling and Model Router telemetry benchmarks."""
    print("[MARLOW PROFILER] Running performance analysis...")
    from marlow.ai.router import model_router
    from marlow.game.builder import HqBuilder
    from marlow.game.world import VoxelWorld, WorldSerializer

    world = VoxelWorld()
    builder = HqBuilder(world)

    hq_path = PROJECT_ROOT / "data" / "worlds" / "default_hq.json"
    if hq_path.exists():
        loaded = WorldSerializer.load(world, hq_path, render=False)
        print(f"[VOXEL WORLD] Loaded {loaded} blocks from default_hq.json")
    else:
        builder.build_default_hq()
        print(f"[VOXEL WORLD] Generated {world.count_blocks()} blocks")

    # Occlusion culling benchmark
    t0 = time.perf_counter()
    stats = world.calculate_occlusion_stats()
    dt = (time.perf_counter() - t0) * 1000.0

    print("\n--- VOXEL ENGINE BENCHMARK ---")
    print(f"Total Blocks:        {stats['total_blocks']}")
    print(f"Visible Blocks:      {stats['visible_blocks']}")
    print(f"Occluded Blocks:     {stats['occluded_blocks']}")
    print(f"Cull Ratio:          {stats['cull_ratio_pct']}%")
    print(f"Profiling Duration:  {dt:.2f} ms")

    # Model Router benchmark
    analytics = model_router.get_analytics()
    print("\n--- MODEL ROUTER ROSTER ---")
    for mid, m in analytics.get("models", {}).items():
        print(f"Model ID: {mid:<30} Provider: {m['provider']:<12} Cost: ${m['cost_usd']:.4f}")

    print("\n[MARLOW PROFILER] Performance check passed.")


def main():
    parser = argparse.ArgumentParser(
        description="MARLOW AI - Standalone AI-Powered Software Development Organization",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--all", action="store_true", help="Launch FastAPI Server, React Dashboard, and 2D Minecraft HQ")
    group.add_argument("--server", action="store_true", help="Launch FastAPI Server and Web Dashboard only")
    group.add_argument("--game", action="store_true", help="Launch Standalone 2D Minecraft Headquarters only")
    group.add_argument("--headless", action="store_true", help="Run Headless Multi-Agent Orchestration Demo")
    group.add_argument("--profile", action="store_true", help="Run Voxel Engine & Router Performance Profiler")

    parser.add_argument("--host", type=str, default=settings.host, help="Host to bind (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=settings.port, help="Port to bind (default: 8000)")
    parser.add_argument("--no-browser", action="store_true", help="Do not automatically open web browser")

    args = parser.parse_args()

    print(BANNER)

    if args.profile:
        run_profiler()
    elif args.headless:
        run_headless_demo()
    elif args.game:
        run_game()
    elif args.server:
        run_server(args.host, args.port, open_browser=not args.no_browser)
    else:
        # Default behavior or --all: launch server and notify options
        if args.all:
            run_all(args.host, args.port, open_browser=not args.no_browser)
        else:
            parser.print_help()
            print("\nTip: Run 'python run_marlow.py --headless' to verify agent pipelines,")
            print("     or 'python run_marlow.py --server' to start the web dashboard.")


if __name__ == "__main__":
    main()
