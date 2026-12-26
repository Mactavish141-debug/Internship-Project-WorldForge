
"""Synthetic warehouse video track for WebRTC streaming tests."""


import logging

import av
import numpy as np
from aiortc import VideoStreamTrack


logger = logging.getLogger(__name__)


class WarehouseVideoTrack(VideoStreamTrack):
    """Generate a synthetic warehouse-camera video stream.

    This is a deterministic demo source, not AI-generated video.
    """

    def __init__(
        self,
        width: int = 640,
        height: int = 360,
        fps: int = 15,
    ) -> None:
        super().__init__()

        if width <= 0 or height <= 0 or fps <= 0:
            raise ValueError("Width, height, and FPS must be positive.")

        self.width = width
        self.height = height
        self.fps = fps
        self.frame_number = 0

        logger.info(
            "Warehouse video track initialized: %sx%s at %s FPS",
            width,
            height,
            fps,
        )

    async def recv(self) -> av.VideoFrame:
        """Generate and return the next video frame."""

        pts, time_base = await self.next_timestamp()

        # Create a warehouse-like background.
        frame = np.zeros(
            (self.height, self.width, 3),
            dtype=np.uint8,
        )

        frame[:, :] = (35, 42, 52)

        # Draw horizontal floor lines.
        horizon = self.height // 2

        for y in range(horizon, self.height, 35):
            frame[y:y + 2, :] = (75, 85, 95)

        # Draw vertical warehouse grid lines.
        for x in range(0, self.width, 80):
            frame[horizon:, x:x + 2] = (75, 85, 95)

        # Draw a stationary warehouse storage area.
        frame[
            horizon - 65:horizon,
            45:150,
        ] = (75, 95, 115)

        frame[
            horizon - 65:horizon,
            490:595,
        ] = (75, 95, 115)

        # Draw a moving demo object.
        object_width = 45
        object_height = 45

        available_width = self.width - object_width

        object_x = (
            self.frame_number * 3
        ) % available_width

        object_y = horizon + 55

        frame[
            object_y:object_y + object_height,
            object_x:object_x + object_width,
        ] = (30, 180, 230)

        # Convert the generated NumPy array into an AV frame.
        video_frame = av.VideoFrame.from_ndarray(
            frame,
            format="rgb24",
        )

        video_frame.pts = pts
        video_frame.time_base = time_base

        self.frame_number += 1

        return video_frame
