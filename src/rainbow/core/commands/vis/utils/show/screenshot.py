"""
Headless frame capture for the k3d visualization.
"""
from __future__ import annotations

# IMPORTs standard
import io
import os
import multiprocessing as mp

# IMPORTs third-party
from PIL import Image
from k3d.headless import get_headless_driver, k3d_remote

# IMPORTs local
from .js_patch import TriadPatch
from rainbow.config import config

# TYPE ANNOTATIONS
from typing import TYPE_CHECKING, Any, Self, Callable
if TYPE_CHECKING:
    # IMPORTs third-party
    from k3d.plot import Plot

    # IMPORTs local
    from rainbow.typing import ImageExtension

# API public
__all__ = ['Screenshot']



def _headless_extra_args(worker: int) -> list[str]:
    """
    Chrome switches that headless rendering needs on snap Chromium.

    Args:
        worker -- int
            Which session to use.

    Returns:
        list[str]: the switches to append to the driver's arguments.
    """

    profile = os.path.realpath(
        os.path.join(config.dir.tmp, f'chrome-profile-{worker}'),
    )
    os.makedirs(profile, exist_ok=True)
    return ['--disable-dev-shm-usage', '--user-data-dir=' + profile]


class Screenshot:
    """
    To capture frames of a ``k3d.plot`` with a headless browser and save them.

    Usage:
        Single Process:
            with Screenshot(plot, name='frames', px=1920) as shots: shots.save('0001')
        Multiprocessing:
            Screenshot.multi(plot, function, indices, name='frames)
    """

    def __init__(
            self,
            plot: Plot,
            name: str = '',
            px: int = 1280,
            label_size: float = 1.2,
            only_canvas: bool = True,
            extra_args: list[str] | None = None,
            axes_helper_pos: tuple[float, float] | None = None,
            extension: ImageExtension = '.png',
            color: int = 0xd5d5d5,
            worker: int = 0,
        ) -> None:
        """
        Captures frames of a ``k3d.plot`` with a headless browser.
        Use the 'save' method to save the frames.

        Args:
            plot -- k3d.plot.Plot
                The plot to render.
            name -- str (default: '')
                The chosen name for the capture session.
            px -- int (default: 1280)
                Output image width and height in pixels.
            label_size -- float (default: 1.2)
                Triad label size in em (CSS unit).
            only_canvas -- bool (default: True)
                Whether to capture only the WebGL canvas instead of the whole page.
            extra_args -- list[str] | None (default: None)
                The extra Chrome switches appended after the ones
                this module needs, e.g. ``['--enable-precise-memory-info']``.
            axes_helper_pos -- tuple[float, float] | None (default: None)
                Where to place the orientation triad in the saved image, as the fraction
                ``(x, y)`` of the image, measured from its bottom-left corner. None keeps k3d
                defaults.
            extension -- ImageExtension (default: '.png')
                The file extension to use for the saved images.
            color -- int (default: 0xd5d5d5)
                The color of the triad in RGB format.
            worker -- int (default: 0)
                The worker id to use.
        """

        # ARGs
        self._plot = plot
        self._px = px
        self._color = color
        self._label_size = label_size
        self._only_canvas = only_canvas
        self._extension = extension
        self._extra_args = extra_args
        self._axes_helper_pos = axes_helper_pos
        self._dir = os.path.join(config.dir.output.k3d.frame, name)
        os.makedirs(self._dir, exist_ok=True)

        # WORKER id
        self._worker = worker

        # INIT single session
        self._driver: Any = None
        self._remote: k3d_remote = None  #type:ignore
        self._patch: TriadPatch = None  #type:ignore

    @classmethod
    def multi(
            cls,
            plot: Plot,
            render: Callable[[dict[str, Any]], None],
            indices: list[int],
            name: str = '',
            px: int = 1280,
            label_size: float = 1.2,
            only_canvas: bool = True,
            extra_args: list[str] | None = None,
            axes_helper_pos: tuple[float, float] | None = None,
            extension: ImageExtension = '.png',
            color: int = 0xd5d5d5,
            processes: int = 1,
            verbose: int = 0,
            flush: bool = False,
        ) -> None:
        """
        Captures frames of a k3d.plot with a headless driver using multiple processes.

        Arguments:
            plot -- k3d.plot.Plot
                The plot to render.
            render -- Callable[[dict[str, Any]], None]
                The render function to use.
            indices -- list[int]
                The indices to render.
            name -- str (default: '')
                The chosen name for the capture session.
            px -- int (default: 1280)
                Output image width and height in pixels.
            label_size -- float (default: 1.2)
                Triad label size in em (CSS unit).
            only_canvas -- bool (default: True)
                Whether to capture only the WebGL canvas instead of the whole page.
            extra_args -- list[str] | None (default: None)
                The extra Chrome switches appended after the ones
                this module needs, e.g. ``['--enable-precise-memory-info']``.
            axes_helper_pos -- tuple[float, float] | None (default: None)
                Where to place the orientation triad in the saved image, as the fraction
                ``(x, y)`` of the image, measured from its bottom-left corner. None keeps k3d
                defaults.
            extension -- ImageExtension (default: '.png')
                The file extension to use for the saved images.
            color -- int (default: 0xd5d5d5)
                The color of the triad in RGB format.
            processes -- int (default: 1)
                The number of processes to use.
            verbose -- int (default: 0)
                The verbosity level for the prints.
            flush -- bool (default: False)
                Whether to flush the prints.
        """

        # NO MULTIPROCESSING
        if processes < 2: 
            cls._run_worker(
                worker=0,
                indices=indices,
                plot=plot,
                render=render,
                name=name,
                px=px,
                label_size=label_size,
                only_canvas=only_canvas,
                extra_args=extra_args,
                axes_helper_pos=axes_helper_pos,
                extension=extension,
                color=color,
                verbose=verbose - 1,
                flush=flush,
            )
        # MULTIPROCESSING
        else:
            # SETUP multiprocessing
            ctx = mp.get_context('fork')
            nb_process = min(processes, len(indices))
            workers: list[mp.context.ForkProcess] = [None] * nb_process  #type:ignore

            # WORKERs loop
            for i in range(nb_process):
                p = ctx.Process(
                    target=cls._run_worker,
                    kwargs=dict(
                        worker=i,
                        indices=indices[i::nb_process],
                        plot=plot,
                        render=render,
                        name=name,
                        px=px,
                        label_size=label_size,
                        only_canvas=only_canvas,
                        extra_args=extra_args,
                        axes_helper_pos=axes_helper_pos,
                        extension=extension,
                        color=color,
                        verbose=verbose - 1,
                        flush=flush,
                    ),
                )
                p.start()
                workers[i] = p
            for p in workers: p.join()

    @classmethod
    def _run_worker(
            cls,
            worker: int,
            indices: list[int],
            plot: Plot,
            render: Callable[[dict[str, Any]], None],
            name: str,
            px: int,
            label_size: float,
            only_canvas: bool,
            extra_args: list[str] | None,
            axes_helper_pos: tuple[float, float] | None,
            extension: ImageExtension,
            color: int,
            verbose: int,
            flush: bool,
        ) -> None:
        """
        Single worker run for the frame creations.
        """

        with cls(
                plot=plot,
                name=name,
                px=px,
                label_size=label_size,
                only_canvas=only_canvas,
                extra_args=extra_args,
                axes_helper_pos=axes_helper_pos,
                extension=extension,
                color=color,
                worker=worker,
            ) as shots:

            # CUBEs loop
            for index in indices:
                # UPDATE plot
                render({'new': index})

                # SAVE
                shots.save(f'{index:04d}', sync=True)

                # PRINT
                if verbose > 1: print(f"{index:04d} -- SAVED PNG.", flush=flush)

    def __enter__(self) -> Self:
        """
        Enters the context.
        Sets up the drive and the remote session.

        Returns:
            Self
                the instance with the driver and remote session open.
        """

        if self._driver is None:
            self._driver = get_headless_driver(
                extra_args=_headless_extra_args(self._worker) + (self._extra_args or []),
            )

        self._remote = k3d_remote(
            k3d_plot=self._plot,
            driver=self._driver,
            width=self._px,
            height=self._px,
            port=0,  # picks a free port
        )

        # MOVE the orientation triad
        if self._axes_helper_pos is not None:
            self._patch = TriadPatch(
                remote=self._remote,
                label=self._label_size,
                pos=self._axes_helper_pos,
                triad_color=self._color,
            )
        return self

    def __exit__(self, *exceptions: Any) -> None: self.close()

    def save(self, ID: str, sync: bool = True) -> str:
        """
        Renders the current scene and saves it.

        Args:
            ID -- str
                The unique identifier of the frame. Used to name the file.
            sync -- bool (default: True)
                Block until the render is complete. Keep True for frame-by-frame capture.

        Returns:
            str: the resolved path written to.
        """

        # CHECK
        self._require_session()

        # SYNC
        path = os.path.join(self._dir, f'frame{ID}{self._extension}')
        if sync: self._sync()

        # AXES label pos
        if self._axes_helper_pos is not None: self._patch.label_sync()

        # SAVE
        self._capture(path)
        return path

    def close(self) -> None:
        """
        Shuts down the headless browser and its HTTP server.
        """

        if self._remote is not None: self._remote.close()
        self._driver = None
        self._remote = None  #type:ignore
        self._patch = None  #type:ignore

    def _sync(self, hold: bool = True) -> None:
        """
        Pushes the plot's current state to the browser and waits for it to render.
        Must be called after changing the voxels/camera and before `_capture`.

        Args:
            hold -- bool (default: True)
                Block until the render is complete. Keep True for frame-by-frame capture.
        """

        self._require_session()
        self._remote.sync(hold_until_refreshed=hold)

    def _capture(self, path: str) -> None:
        """
        Renders the current scene and saves it.

        Args:
            path -- str
                The file to write.
        """

        png: bytes = self._remote.get_screenshot(only_canvas=self._only_canvas)

        if self._extension == '.png':
            with open(path, 'wb') as file: file.write(png)
        else:
            img = Image.open(io.BytesIO(png)).convert('RGB')
            img.save(path)

    def _require_session(self) -> None:
        """
        Checks that a headless session is open.

        Raises:
            RuntimeError: If no headless session is open.
        """

        if self._remote is None:
            raise RuntimeError("No headless session is open. Use Screenshot as a context manager.")
