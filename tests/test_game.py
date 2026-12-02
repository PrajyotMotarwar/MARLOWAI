"""Test Phase 2 2D Minecraft HQ World, Builder, Persistence, and Lighting."""

from pathlib import Path
from marlow.game.blocks import block_registry
from marlow.game.builder import HqBuilder
from marlow.game.lighting import DayNightCycle
from marlow.game.player import MarlowPlayer
from marlow.game.sounds import sound_manager
from marlow.game.textures import texture_manager
from marlow.game.world import VoxelWorld, WorldSerializer


def test_block_registry():
    parquet = block_registry.require("oak_parquet")
    assert parquet.id == "oak_parquet"
    assert parquet.is_solid is True

    podium = block_registry.require("decision_podium")
    assert podium.is_interactive is True
    assert podium.interaction_type == "podium"

    hotbar = block_registry.get_hotbar_defaults()
    assert len(hotbar) == 9
    assert hotbar[0].id == "oak_parquet"


def test_sound_manager():
    # Verify procedural wav files exist
    assert (sound_manager.sounds_dir / "place.wav").exists()
    assert (sound_manager.sounds_dir / "break.wav").exists()
    assert (sound_manager.sounds_dir / "bell.wav").exists()
    assert (sound_manager.sounds_dir / "click.wav").exists()
    assert (sound_manager.sounds_dir / "terminal.wav").exists()


def test_texture_manager():
    tex_path = texture_manager.get_block_texture_path("oak_parquet.png")
    assert tex_path is not None
    assert Path(tex_path).exists()


def test_voxel_world_and_chunk_operations():
    world = VoxelWorld()
    assert world.count_blocks() == 0

    # Place blocks
    world.set_block(0, 0, 0, "oak_parquet", play_sound=False, render_immediate=False)
    world.set_block(1, 0, 0, "walnut_panel", play_sound=False, render_immediate=False)
    world.set_block(25, 0, 25, "glow_panel", play_sound=False, render_immediate=False)  # in chunk (1, 1)

    assert world.count_blocks() == 3
    assert world.get_block(0, 0, 0) == "oak_parquet"
    assert world.get_block(1, 0, 0) == "walnut_panel"
    assert world.get_block(25, 0, 25) == "glow_panel"

    # Break block
    broken = world.break_block(1, 0, 0, play_sound=False)
    assert broken == "walnut_panel"
    assert world.get_block(1, 0, 0) is None
    assert world.count_blocks() == 2


def test_world_serializer(tmp_path: Path):
    world = VoxelWorld()
    world.set_block(5, 1, 5, "plaster_panel", play_sound=False, render_immediate=False)
    world.set_block(5, 2, 5, "glow_panel", play_sound=False, render_immediate=False)

    save_path = tmp_path / "test_world.json"
    WorldSerializer.save(world, save_path)
    assert save_path.exists()

    new_world = VoxelWorld()
    loaded_count = WorldSerializer.load(new_world, save_path, render=False)
    assert loaded_count == 2
    assert new_world.get_block(5, 1, 5) == "plaster_panel"
    assert new_world.get_block(5, 2, 5) == "glow_panel"


def test_hq_builder():
    world = VoxelWorld()
    builder = HqBuilder(world)

    builder.build_room(
        center=(0, 0, 0),
        width=10,
        length=10,
        height=4,
    )
    assert world.count_blocks() > 50

    # Test workstation builder
    builder.build_workstation((2, 1, 2))
    assert world.get_block(2, 1, 2) == "walnut_panel"
    assert world.get_block(3, 1, 2) == "walnut_panel"
    assert world.get_block(2, 2, 2) == "workstation_monitor"


def test_day_night_cycle():
    cycle = DayNightCycle(cycle_duration_seconds=100.0, start_time_ratio=0.5)
    # At 0.5 (noon), time string should be 12:00
    assert cycle.get_clock_string() == "12:00"

    # Advance 25 seconds (quarter cycle) -> 18:00
    cycle.update(25.0)
    assert cycle.get_clock_string() == "18:00"


def test_player_hotbar_selection():
    world = VoxelWorld()
    player = MarlowPlayer(world)

    assert player.selected_slot_index == 0
    assert player.selected_block.id == "oak_parquet"

    # Switch slot
    player.select_slot(3)
    assert player.selected_slot_index == 3
    assert player.selected_block.id == "plaster_panel"

    # Toggle camera
    assert player.is_third_person is False
    player.toggle_camera_perspective()
    assert player.is_third_person is True
    player.toggle_camera_perspective()
    assert player.is_third_person is False


def test_voxel_occlusion_culling():
    world = VoxelWorld()
    # Build a solid 3x3x3 cube of plaster_panel (27 blocks)
    for x in range(3):
        for y in range(3):
            for z in range(3):
                world.set_block(x, y, z, "plaster_panel", play_sound=False, render_immediate=False)

    assert world.count_blocks() == 27
    # Center block (1, 1, 1) is completely surrounded by solid blocks
    assert world.is_block_occluded(1, 1, 1) is True
    # Corner block (0, 0, 0) is exposed
    assert world.is_block_occluded(0, 0, 0) is False
    # Outer block (1, 0, 1) has bottom exposed
    assert world.is_block_occluded(1, 0, 1) is False

    stats = world.calculate_occlusion_stats()
    assert stats["total_blocks"] == 27
    assert stats["occluded_blocks"] == 1
    assert stats["visible_blocks"] == 26
    assert stats["cull_ratio_pct"] > 0

    # Interactive blocks must never be occluded
    world.set_block(1, 1, 1, "console_terminal", play_sound=False, render_immediate=False)
    assert world.is_block_occluded(1, 1, 1) is False

    # Performance stats in render_all
    perf = world.render_all(occlusion_culling=True)
    assert perf["total_blocks"] == 27
    assert perf["rendered_entities"] == 27
    assert perf["culled_entities"] == 0
    assert "render_duration_ms" in perf
