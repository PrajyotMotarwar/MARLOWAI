"""Main entry point for the Marlow AI Python 2D Minecraft Headquarters Desktop Game."""

import math
import random
import sys
import tkinter as tk
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from marlow.game.agents_manager import agents_manager
from marlow.game.builder import HqBuilder
from marlow.game.ingame_ui import ingame_ui
from marlow.game.interactive import in_game_modal, interactive_registry
from marlow.game.lighting import DayNightCycle
from marlow.game.net_client import voxel_net_client
from marlow.game.player import MarlowPlayer
from marlow.game.rooms import room_registry
from marlow.game.world import VoxelWorld, WorldSerializer
from marlow.server.protocol import AgentState

# Floor tile palette inspired by Minecraft blocks
FLOOR_COLORS = {
    "oak_parquet": ("#8F6941", "#7E5B37"),
    "terracotta_tile": ("#9E513F", "#8A4332"),
    "plaster_panel": ("#CBD5E1", "#B8C4D4"),
    "walnut_panel": ("#5B3E2B", "#4C3322"),
    "cobblestone": ("#64748B", "#526075"),
    "quartz_block": ("#E2E8F0", "#CBD5E1"),
}

STATE_COLORS = {
    AgentState.IDLE: "#94A3B8",
    AgentState.THINKING: "#F59E0B",
    AgentState.PLANNING: "#A855F7",
    AgentState.RESEARCHING: "#8B5CF6",
    AgentState.READING: "#8B5CF6",
    AgentState.WORKING: "#38BDF8",
    AgentState.EDITING: "#38BDF8",
    AgentState.RUNNING: "#0EA5E9",
    AgentState.TESTING: "#EC4899",
    AgentState.DEBUGGING: "#F43F5E",
    AgentState.REVIEWING: "#6366F1",
    AgentState.WAITING_USER: "#F97316",
    AgentState.WAITING_FOR_APPROVAL: "#F97316",
    AgentState.CELEBRATING: "#22C55E",
    AgentState.COMPLETED: "#10B981",
    AgentState.DONE: "#10B981",
    AgentState.BLOCKED: "#EF4444",
    AgentState.FAILED: "#DC2626",
    AgentState.ERROR: "#DC2626",
}


class MarlowMinecraft2DApp:
    """Interactive Tkinter 2D Canvas Minecraft-style Headquarters simulation."""

    def __init__(
        self,
        world: VoxelWorld,
        player: MarlowPlayer,
        lighting: DayNightCycle,
        connect_network: bool = True,
    ) -> None:
        self.world = world
        self.player = player
        self.lighting = lighting
        self.connect_network = connect_network

        self.root = tk.Tk()
        self.root.title("MARLOW AI - 2D Minecraft Headquarters")
        self.root.geometry("1280x820")
        self.root.configure(bg="#0B1120")

        self.tile_px = 18.0
        self.pan_x = 0.0
        self.pan_y = 0.0
        self.keys_down: set = set()
        self.selected_agent_id: Optional[str] = "marlow"
        self.selected_terminal_id: Optional[str] = None
        self.tick_count = 0
        self.rng = random.Random(42)
        self.wander_timers: Dict[str, float] = {
            a.agent_id: self.rng.uniform(1.0, 5.0) for a in agents_manager.list_agents()
        }

        self._build_ui()
        self._bind_events()

        if self.connect_network:
            try:
                voxel_net_client.on("agent.state", self._on_network_agent_event)
                voxel_net_client.on("agent.message", self._on_network_comms)
                voxel_net_client.start()
            except Exception:
                pass

    def _build_ui(self) -> None:
        # Top HUD Bar
        top_bar = tk.Frame(self.root, bg="#0F172A", height=44, highlightbackground="#1E293B", highlightthickness=1)
        top_bar.pack(side=tk.TOP, fill=tk.X)

        self.hud_label = tk.Label(
            top_bar,
            text="MARLOW AI | 2D Minecraft HQ | 18/18 Agents Online",
            fg="#38BDF8",
            bg="#0F172A",
            font=("Consolas", 11, "bold"),
            padx=12,
        )
        self.hud_label.pack(side=tk.LEFT, pady=8)

        btn_specs = [
            ("[TAB] Roster", ingame_ui.open_roster),
            ("[K] Kanban", ingame_ui.open_kanban),
            ("[M] Dispatch", self._open_mission_dialog),
            ("[C] Comms", ingame_ui.open_comms_feed),
            ("[F5] Camera", self.player.toggle_camera_perspective),
            ("[H] Help", ingame_ui.open_help),
        ]
        for label, cmd in reversed(btn_specs):
            tk.Button(
                top_bar,
                text=label,
                command=cmd,
                bg="#1E293B",
                fg="#E2E8F0",
                activebackground="#334155",
                activeforeground="#FFFFFF",
                relief=tk.FLAT,
                font=("Consolas", 9, "bold"),
                padx=8,
                pady=4,
            ).pack(side=tk.RIGHT, padx=4, pady=6)

        # Center split: Canvas + Right Inspector
        center_frame = tk.Frame(self.root, bg="#0B1120")
        center_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(
            center_frame,
            bg="#0D1526",
            highlightthickness=0,
        )
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        right_panel = tk.Frame(
            center_frame,
            width=290,
            bg="#0F172A",
            highlightbackground="#1E293B",
            highlightthickness=1,
        )
        right_panel.pack(side=tk.RIGHT, fill=tk.Y)
        right_panel.pack_propagate(False)

        tk.Label(
            right_panel,
            text="AGENT / TERMINAL INSPECTOR",
            fg="#94A3B8",
            bg="#0F172A",
            font=("Consolas", 10, "bold"),
            pady=10,
        ).pack(fill=tk.X)

        self.inspector_text = tk.Text(
            right_panel,
            bg="#020617",
            fg="#E2E8F0",
            font=("Consolas", 9),
            relief=tk.FLAT,
            wrap=tk.WORD,
            height=18,
            padx=10,
            pady=10,
        )
        self.inspector_text.pack(fill=tk.X, padx=10, pady=4)

        tk.Label(
            right_panel,
            text="LIVE ACTIVITY LOG",
            fg="#94A3B8",
            bg="#0F172A",
            font=("Consolas", 10, "bold"),
            pady=8,
        ).pack(fill=tk.X)

        self.log_text = tk.Text(
            right_panel,
            bg="#020617",
            fg="#94A3B8",
            font=("Consolas", 8),
            relief=tk.FLAT,
            wrap=tk.WORD,
            padx=10,
            pady=8,
        )
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        # Bottom Hotbar
        bottom_bar = tk.Frame(self.root, bg="#0F172A", height=40, highlightbackground="#1E293B", highlightthickness=1)
        bottom_bar.pack(side=tk.BOTTOM, fill=tk.X)
        self.hotbar_label = tk.Label(
            bottom_bar,
            text="",
            fg="#E2E8F0",
            bg="#0F172A",
            font=("Consolas", 9),
            padx=12,
        )
        self.hotbar_label.pack(side=tk.LEFT, pady=8)

    def _bind_events(self) -> None:
        self.root.bind("<KeyPress>", self._on_key_down)
        self.root.bind("<KeyRelease>", self._on_key_up)
        self.canvas.bind("<Button-1>", self._on_canvas_click)
        self.canvas.bind("<MouseWheel>", self._on_mouse_wheel)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _on_network_agent_event(self, payload: Dict[str, Any]) -> None:
        aid = (payload.get("agent_id") or "").lower()
        agent = agents_manager.get_agent(aid)
        if agent and payload.get("activity"):
            agent.say(str(payload["activity"])[:34], duration=5.5)

    def _on_network_comms(self, payload: Dict[str, Any]) -> None:
        sender = payload.get("sender_id") or payload.get("sender") or "marlow"
        content = payload.get("content") or payload.get("message") or ""
        if content:
            ingame_ui.recent_logs.append(f"[{sender}] {str(content)[:70]}")
            agent = agents_manager.get_agent(str(sender).lower())
            if agent:
                agent.say(str(content)[:34], duration=6.0)

    def _open_mission_dialog(self) -> None:
        dialog = tk.Toplevel(self.root)
        dialog.title("Dispatch Goal to Marlow AI")
        dialog.geometry("480x190")
        dialog.configure(bg="#0F172A")

        tk.Label(
            dialog,
            text="Enter a software project goal for Marlow & 18 agents:",
            fg="#E2E8F0",
            bg="#0F172A",
            font=("Consolas", 10, "bold"),
            pady=10,
        ).pack()

        entry = tk.Entry(dialog, width=54, bg="#020617", fg="#FFFFFF", insertbackground="#38BDF8", font=("Consolas", 10))
        entry.insert(0, "Build a student management web app with auth and attendance tracking")
        entry.pack(padx=16, pady=6)

        def submit() -> None:
            feedback = ingame_ui.dispatch_mission(entry.get())
            ingame_ui.recent_logs.append(f"[You] {feedback}")
            marlow = agents_manager.get_agent("marlow")
            if marlow:
                marlow.set_state(AgentState.PLANNING, activity="Decomposing new goal")
                marlow.say("Planning new project DAG!", duration=6.0)
            dialog.destroy()

        tk.Button(
            dialog,
            text="Dispatch to Organization",
            command=submit,
            bg="#0EA5E9",
            fg="#FFFFFF",
            font=("Consolas", 10, "bold"),
            relief=tk.FLAT,
            padx=14,
            pady=6,
        ).pack(pady=12)

    def _on_key_down(self, event: tk.Event) -> None:
        key = (event.keysym or "").lower()
        self.keys_down.add(key)
        if key == "tab":
            ingame_ui.open_roster()
            return "break"
        elif key == "k":
            ingame_ui.open_kanban()
        elif key == "m":
            self._open_mission_dialog()
        elif key == "c":
            ingame_ui.open_comms_feed()
        elif key == "h":
            ingame_ui.open_help()
        elif key == "f5":
            self.player.toggle_camera_perspective()
        elif key == "escape":
            if ingame_ui.is_screen_open:
                ingame_ui.close_screen()
            elif in_game_modal.is_open:
                in_game_modal.close()
        elif key in "123456789":
            self.player.select_slot(int(key) - 1)
        elif key == "e":
            self._interact_nearest()

    def _on_key_up(self, event: tk.Event) -> None:
        self.keys_down.discard((event.keysym or "").lower())

    def _on_mouse_wheel(self, event: tk.Event) -> None:
        factor = 1.1 if event.delta > 0 else 0.9
        self.tile_px = max(9.0, min(32.0, self.tile_px * factor))

    def _world_to_screen(self, wx: float, wz: float) -> Tuple[float, float]:
        cw = max(1, self.canvas.winfo_width())
        ch = max(1, self.canvas.winfo_height())
        if self.player.is_third_person:
            cam_x, cam_z = 0.0, 0.0
        else:
            cam_x, cam_z = self.player.pos[0], self.player.pos[2]
        sx = (cw * 0.5) + (wx - cam_x + self.pan_x) * self.tile_px
        sy = (ch * 0.5) + (wz - cam_z + self.pan_y) * self.tile_px
        return sx, sy

    def _on_canvas_click(self, event: tk.Event) -> None:
        best_aid = None
        best_dist = 24.0
        for agent in agents_manager.list_agents():
            ax, _, az = agent.current_pos
            sx, sy = self._world_to_screen(ax, az)
            d = math.hypot(event.x - sx, event.y - sy)
            if d < best_dist:
                best_dist = d
                best_aid = agent.agent_id
        if best_aid:
            self.selected_agent_id = best_aid
            agent = agents_manager.get_agent(best_aid)
            if agent:
                agent.say(f"{agent.name}: {agent.current_activity[:26]}", duration=4.5)

    def _interact_nearest(self) -> None:
        px, _, pz = self.player.pos
        closest = min(
            agents_manager.list_agents(),
            key=lambda a: math.hypot(a.current_pos[0] - px, a.current_pos[2] - pz),
        )
        self.selected_agent_id = closest.agent_id
        closest.say(f"Hi! I am {closest.name} ({closest.department.value})", duration=5.0)

    def _tick(self) -> None:
        dt = 0.033
        self.tick_count += 1

        # Player WASD movement
        dx = (1.0 if "d" in self.keys_down or "right" in self.keys_down else 0.0) - (
            1.0 if "a" in self.keys_down or "left" in self.keys_down else 0.0
        )
        dz = (1.0 if "s" in self.keys_down or "down" in self.keys_down else 0.0) - (
            1.0 if "w" in self.keys_down or "up" in self.keys_down else 0.0
        )
        if dx != 0.0 or dz != 0.0:
            self.player.move_2d(dx, dz, step=0.35)

        # Keep idle agents gently wandering around their room or returning to desks
        for agent in agents_manager.list_agents():
            if agent.current_state == AgentState.IDLE and agent.target_pos is None:
                self.wander_timers[agent.agent_id] = self.wander_timers.get(agent.agent_id, 3.0) - dt
                if self.wander_timers[agent.agent_id] <= 0.0:
                    self.wander_timers[agent.agent_id] = self.rng.uniform(3.5, 7.0)
                    wx, wy, wz = agent.workstation_pos
                    ox = self.rng.uniform(-2.2, 2.2)
                    oz = self.rng.uniform(-2.0, 2.0)
                    agent.walk_to((wx + ox, wy, wz + oz))

        self.lighting.update(dt)
        agents_manager.update_all(dt)
        clock_str = self.lighting.get_clock_string()
        active_count = sum(
            1 for a in agents_manager.list_agents() if a.current_state != AgentState.IDLE
        )
        ingame_ui.update_hud(
            active_count=active_count or len(agents_manager.list_agents()),
            tasks_count=len(voxel_net_client.cached_tasks),
            clock=clock_str,
        )

        self._render_canvas()
        if self.tick_count % 6 == 0:
            self._refresh_sidebar()

        self.root.after(33, self._tick)

    def _render_canvas(self) -> None:
        c = self.canvas
        c.delete("all")
        t = self.tile_px
        cw = max(1, c.winfo_width())
        ch = max(1, c.winfo_height())

        # Night tint overlay background
        c.configure(bg="#0B1120" if self.lighting.is_day else "#050914")

        # 1. Draw Rooms & Minecraft Checkerboard Floors
        for room in room_registry.list_all_rooms():
            min_x, max_x, _, _, min_z, max_z = room.bounds
            x1, y1 = self._world_to_screen(min_x, min_z)
            x2, y2 = self._world_to_screen(max_x, max_z)

            if x2 < -40 or x1 > cw + 40 or y2 < -40 or y1 > ch + 40:
                continue

            col_a, col_b = FLOOR_COLORS.get(room.floor_block, ("#64748B", "#526075"))
            c.create_rectangle(x1, y1, x2, y2, fill=col_a, outline="#1E293B", width=max(2, int(t * 0.22)))

            # Checkerboard inner tiles
            cols = max(1, max_x - min_x)
            rows = max(1, max_z - min_z)
            for gx in range(cols):
                for gz in range(rows):
                    if (gx + gz) % 2 == 1:
                        tx1, ty1 = self._world_to_screen(min_x + gx, min_z + gz)
                        tx2, ty2 = self._world_to_screen(min_x + gx + 1, min_z + gz + 1)
                        c.create_rectangle(tx1, ty1, tx2, ty2, fill=col_b, outline="")

            # Workstation monitors
            for ws in room.workstations:
                mx, _, mz = ws.monitor_pos
                sx, sy = self._world_to_screen(mx, mz)
                c.create_rectangle(sx - t * 0.42, sy - t * 0.3, sx + t * 0.42, sy + t * 0.3, fill="#3B2A1E", outline="#1F1610")
                c.create_rectangle(sx - t * 0.24, sy - t * 0.16, sx + t * 0.24, sy + t * 0.14, fill="#22D3EE", outline="#0284C7")

            # Room label plate
            c.create_text(
                (x1 + x2) * 0.5,
                y1 + 10,
                text=room.name.upper(),
                fill="#E2E8F0",
                font=("Consolas", max(7, int(t * 0.42)), "bold"),
            )

        # 2. Draw Player Avatar (WASD controllable)
        px, _, pz = self.player.pos
        psx, psy = self._world_to_screen(px, pz)
        c.create_oval(psx - t * 0.45, psy - t * 0.45, psx + t * 0.45, psy + t * 0.45, outline="#38BDF8", width=2)
        c.create_rectangle(psx - t * 0.3, psy - t * 0.25, psx + t * 0.3, psy + t * 0.25, fill="#0EA5E9", outline="#FFFFFF")
        c.create_rectangle(psx - t * 0.22, psy - t * 0.52, psx + t * 0.22, psy - t * 0.1, fill="#F3C9A8", outline="#1E293B")
        c.create_text(psx, psy - t * 0.72, text="YOU (WASD)", fill="#38BDF8", font=("Consolas", 8, "bold"))

        # 3. Draw 18 Animated Pixelated Minecraft Agents + Speech Bubbles
        for agent in agents_manager.list_agents():
            ax, _, az = agent.current_pos
            sx, sy = self._world_to_screen(ax, az)
            sy -= agent.bounce_offset

            is_sel = agent.agent_id == self.selected_agent_id
            state_col = STATE_COLORS.get(agent.current_state, "#94A3B8")

            if is_sel:
                c.create_oval(sx - t * 0.6, sy - t * 0.6, sx + t * 0.6, sy + t * 0.6, outline="#FBBF24", width=2)

            # Shadow
            c.create_oval(sx - t * 0.32, sy + t * 0.16, sx + t * 0.32, sy + t * 0.42, fill="#090D16", outline="")

            # Torso + oscillating pixelated arms
            swing = agent.arm_phase * (t * 0.18)
            c.create_rectangle(sx - t * 0.4, sy - t * 0.16 + swing, sx - t * 0.22, sy + t * 0.22 + swing, fill=agent.color_hex, outline="#0F172A")
            c.create_rectangle(sx + t * 0.22, sy - t * 0.16 - swing, sx + t * 0.4, sy + t * 0.22 - swing, fill=agent.color_hex, outline="#0F172A")
            c.create_rectangle(sx - t * 0.24, sy - t * 0.18, sx + t * 0.24, sy + t * 0.24, fill=agent.color_hex, outline="#0F172A")

            # Minecraft-style square head + eyes
            c.create_rectangle(sx - t * 0.22, sy - t * 0.56, sx + t * 0.22, sy - t * 0.12, fill="#F1C7A6", outline="#0F172A")
            c.create_rectangle(sx - t * 0.22, sy - t * 0.56, sx + t * 0.22, sy - t * 0.42, fill=agent.color_hex, outline="")
            c.create_rectangle(sx - t * 0.12, sy - t * 0.32, sx - t * 0.04, sy - t * 0.24, fill="#0F172A", outline="")
            c.create_rectangle(sx + t * 0.04, sy - t * 0.32, sx + t * 0.12, sy - t * 0.24, fill="#0F172A", outline="")

            # Nameplate & Status Dot
            c.create_text(sx, sy + t * 0.56, text=agent.name, fill="#F8FAFC", font=("Consolas", 8, "bold"))
            c.create_oval(sx + t * 0.26, sy - t * 0.56, sx + t * 0.44, sy - t * 0.38, fill=state_col, outline="#0F172A")

            # Floating speech bubble
            if agent.speech_bubble:
                msg = agent.speech_bubble[:28]
                bw = max(70, len(msg) * 6 + 14)
                c.create_rectangle(sx - bw * 0.5, sy - t * 1.45, sx + bw * 0.5, sy - t * 0.72, fill="#0F172A", outline=state_col)
                c.create_text(sx, sy - t * 1.08, text=msg, fill="#F8FAFC", font=("Consolas", 7))

    def _refresh_sidebar(self) -> None:
        self.hud_label.config(text=ingame_ui.hud_text or "MARLOW AI - 2D Minecraft HQ")
        cam_mode = "Full HQ Overview" if self.player.is_third_person else "Follow Player"
        self.hotbar_label.config(
            text=(
                f"Hotbar [{self.player.selected_slot_index + 1}/9]: {self.player.selected_block.name}  |  "
                f"Camera [F5]: {cam_mode}  |  Controls: WASD Move • Wheel Zoom • Click Agent • [E] Talk • [M] Dispatch Goal"
            )
        )

        # Inspector details
        self.inspector_text.delete("1.0", tk.END)
        agent = agents_manager.get_agent(self.selected_agent_id or "marlow")
        if ingame_ui.active_screen == "roster":
            lines = ["== 18 AGENTS ROSTER =="]
            for a in agents_manager.list_agents():
                lines.append(f"{a.name:<9} [{a.current_state.value}]")
            self.inspector_text.insert(tk.END, "\n".join(lines))
        elif ingame_ui.active_screen == "help":
            lines = ["== CONTROLS =="]
            for k, desc in (ingame_ui.active_payload or {}).get("controls", []):
                lines.append(f"[{k}] {desc}")
            self.inspector_text.insert(tk.END, "\n".join(lines))
        elif agent:
            info = (
                f"Agent:      {agent.name}\n"
                f"Department: {agent.department.value}\n"
                f"Model:      {agent.assigned_model}\n"
                f"State:      {agent.current_state.value.upper()}\n"
                f"Task:       {agent.current_task_id or 'None'}\n"
                f"Sitting:    {agent.is_sitting}\n\n"
                f"Activity:\n{agent.current_activity}\n\n"
                f"Click any character or press [E] near them to inspect live work."
            )
            self.inspector_text.insert(tk.END, info)

        # Recent logs
        self.log_text.delete("1.0", tk.END)
        self.log_text.insert(tk.END, "\n".join(ingame_ui.recent_logs[-14:]))

    def _on_close(self) -> None:
        if self.connect_network:
            try:
                voxel_net_client.stop()
            except Exception:
                pass
        self.root.destroy()

    def run(self) -> None:
        self.root.after(33, self._tick)
        self.root.mainloop()


def create_game_app(connect_network: bool = True):
    """Initialize and configure the 2D Minecraft HQ application and world state."""
    world = VoxelWorld()
    builder = HqBuilder(world)

    default_world_path = PROJECT_ROOT / "data" / "worlds" / "default_hq.json"
    if default_world_path.exists():
        WorldSerializer.load(world, default_world_path, render=False)
    else:
        builder.build_default_hq()
        WorldSerializer.save(world, default_world_path)

    lighting = DayNightCycle(cycle_duration_seconds=360.0)
    lighting.setup_lights()

    agents_manager.spawn_all()

    player = MarlowPlayer(world=world, start_pos=(0, 2, 0))
    player.setup()

    app = MarlowMinecraft2DApp(
        world=world,
        player=player,
        lighting=lighting,
        connect_network=connect_network,
    )
    return app, world, player, lighting, agents_manager


def main():
    """Run the 2D Minecraft HQ desktop game loop."""
    print("Launching MARLOW AI 2D Minecraft Headquarters...")
    app, _, _, _, _ = create_game_app()
    app.run()


if __name__ == "__main__":
    main()
