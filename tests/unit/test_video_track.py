
"""Unit tests for the synthetic warehouse video track."""

import asyncio

import pytest

from backend.services.video_track import WarehouseVideoTrack


def test_video_track_initialization():
    track = WarehouseVideoTrack()

    assert track.width == 640
    assert track.height == 360
    assert track.fps == 15
    assert track.frame_number == 0

    track.stop()


@pytest.mark.parametrize(
    "width,height,fps",
    [
        (0, 360, 15),
        (640, 0, 15),
        (640, 360, 0),
        (-640, 360, 15),
    ],
)
def test_invalid_video_track_configuration(width, height, fps):
    with pytest.raises(ValueError):
        WarehouseVideoTrack(width=width, height=height, fps=fps)


def test_video_frame_generation():
    async def generate_frame():
        track = WarehouseVideoTrack()

        try:
            frame = await track.recv()

            assert frame.width == 640
            assert frame.height == 360
            assert frame.format.name == "rgb24"
            assert track.frame_number == 1
            assert frame.pts is not None
            assert frame.time_base is not None

        finally:
            track.stop()

    asyncio.run(generate_frame())


def test_multiple_video_frames():
    async def generate_frames():
        track = WarehouseVideoTrack()

        try:
            first_frame = await track.recv()
            second_frame = await track.recv()

            assert first_frame.width == second_frame.width
            assert first_frame.height == second_frame.height
            assert track.frame_number == 2
            assert second_frame.pts > first_frame.pts

        finally:
            track.stop()

    asyncio.run(generate_frames())
