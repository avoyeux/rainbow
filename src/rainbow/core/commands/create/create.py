"""
To create the HDF5 data files with the cubes data and metadata.
A lot of different data is saved in the file to make any further manipulation or visualization more
easy.
"""
from __future__ import annotations

# IMPORTs standard
import os
import re
import multiprocessing as mp
from glob import glob
from datetime import datetime

# IMPORTs third-party
import h5py
import scipy
import sunpy
import sparse
import astropy
import numpy as np
import sunpy.coordinates
from astropy import units as u

# IMPORTs personal
from common import Decorators, CustomDate

# IMPORTs local
from rainbow.config import config
from rainbow.core.utils import Shared, Check, Date
from .utils import Border, Stereo, Sdo, Polynomial, Dx, Feet
from .base import BaseHDF5Protuberance

# TYPE ANNOTATIONs
from typing import Any, Callable, cast, TYPE_CHECKING
if TYPE_CHECKING:
    # IMPORTs third-party
    import numpy.typing as npt
    from sitools2.clients.sdo_data import SdoData

    # IMPORTs local
    from rainbow.typing import QueueType, ChoicesDict

# API public
__all__ = ['Create']

# todo group names: integration, fit, params, All, Clean
#todo need to think about the 'Raw' group as it seems it only has one group inside it
#todo change structure so that integrated inside 'Filtered'



class Create(BaseHDF5Protuberance):
    """
    To create cubes with and/or without feet in an HDF5 file.
    """

    def __init__(
            self,
            choices: ChoicesDict,
            points: int = int(1e6),
            feet_lon_lat: tuple[tuple[float, float], tuple[float, float]] = (
                (-177, 14.5),
                (-163.5, -16.5),
            ),
            feet_sigma: float = 1e-4,
            south_leg_sigma: float = 5,
            leg_threshold: float = 0.03,
            no_feet: bool = False,
            compression_lvl: int | None = 9,
            processes: int = 1,
            verbose: int = 0,
            flush: bool = False,
        ) -> None:
        """
        todo update docstring
        To create the cubes with and/or without feet in an HDF5 file.

        Args:
            filename -- str (default: 'data.h5')
                The filename of the file to be saved.
            integration_time -- list[int] (default: [24])
                The time(s) in hours used in the time integration of the data. When set to [],
                no time integration is done.
            polynomial_points -- int (default: int(1e6))
                The number of points used when recreating the polynomial gotten from the curve
                fitting of the data.
            polynomial_order -- list[int] (default: [3, 4, 5])
                The order(s) used for the polynomial fit of the data. When set to [], no polynomial
                fit is done.
            feet_lon_lat -- tuple[tuple[float, float], tuple[float, float]] (default: (
                (-177, 14.5),
                (-163.5, -16.5),
            ))
                The positions of the feet in re-projected Heliographic Carrington coordinates.
            feet_sigma -- float (default: 1e-4)
                The sigma uncertainty in the feet used during the curve fitting of the data points.
            south_leg_sigma -- float (default: 5)
                The sigma uncertainty in the south leg used during the curve fitting of the data
                points.
            leg_threshold -- float (default: 0.03)
                The threshold used to filter the data in the feet curve fitting.
            full -- bool (default: False)
                Whether to save all the data. In the case when 'full' is True, the raw coordinates
                of the polynomial curve are also saved, where as only the indexes that can be
                directly used as coords in a sparse.COO object.
            no_feet -- bool (default: False)
                Whether to not add the feet to the data. Defaults to False.
            compression_lvl -- int | None (default: 9)
                The level of compression used in the HDF5 file. If None, no compression is done.
            processes -- int (default: 1)
                The number of processes used in the multiprocessing.
            verbose -- int (default: 0)
                The verbosity level for the prints.
            flush -- bool (default: False)
                Whether to flush the prints.
        """

        # PARENT
        super().__init__(config.file.data, compression_lvl)

        # CONFIG
        self._processes = processes
        self._verbose = verbose
        self._flush = flush

        # CHOICEs
        self._choices = Check.choices(choices)

        # CONSTANTs
        self._sdo = Sdo()
        # self._sdo_metadata: list[SdoData] = Sdo().metadata
        # self._max_len: int = len(self._sdo_metadata)
        # self._nb_processes: int = min(self._processes, self._max_len)
        self._feet_options: list[str] = ['', ' with feet'] if not no_feet else ['']  # ! change this
        # self._first_datetime: datetime = self._sdo_metadata[0].date_obs

        # ARGUMENTs
        # self._integration_time = [time * 3600 for time in integration_time]
        self._polynomial_points = points
        # self._feet_sigma = feet_sigma
        # self._south_leg_sigma = south_leg_sigma
        # self._leg_threshold = leg_threshold
        self._no_feet = no_feet

        # SETUP
        self._paths = self._setup_path()
        self._feet = self._setup_feet(feet_lon_lat)
        self._border, self._dx = self._defaults()
        self._date = self._get_date()
        self._sdo = Sdo()
        self._stereo = Stereo()

        # RUN
        self._create()

    def _setup_path(self) -> dict[str, str]:
        """
        Gives the directory and file paths as a dictionary.

        Returns:
            dict[str, str]
                The directory and file paths.
        """

        # PATHs
        paths = {
            'cubes': config.dir.input.cubes,
            'intensities': config.dir.input.stereo.wave304.int,
            'save': config.dir.output.hdf5,
        }
        return paths

    def _get_date(self) -> Date:
        # todo add docstring

        # STEREO files
        paths_stereo = sorted(glob(os.path.join(self._paths['intensities'], '*.png')))
        pattern = re.compile(
                    r'(?P<number>\d{4})_(?P<date>\d{4}-\d{2}-\d{2}T\d{2}-\d{2}-\d{2})\.\d{3}\.png'
        )

        # DATEs
        matches = [
            matched
            for path in paths_stereo
            if (matched := pattern.match(os.path.basename(path))) is not None
        ]
        stereo_dates = [
            datetime.strptime(matched.group('date'), '%Y-%m-%dT%H-%M-%S')
            for matched in matches
        ]
        dates = Date(stereo_dates)
        return dates

    def _defaults(self) -> tuple[Border, Dx]:
        #todo add docstring

        # FIRST file
        cube = scipy.io.readsav(os.path.join(self._paths['cubes'], f"cube000.save"))

        # BORDER n RESOLUTION
        border = Border(
            xt_min=cube.xt_min,
            yt_min=cube.yt_min,
            zt_min=cube.zt_min,
        )
        dx = Dx(cube.dx)
        return border, dx

    def _setup_feet(
            self,
            lon_lat: tuple[tuple[int | float, int | float], ...],
        ) -> astropy.coordinates.SkyCoord:
        """
        Gives the 2 feet positions as an astropy.coordinates.SkyCoord object in Carrington
        Heliographic Coordinates. 

        Args:
            lon_lat (tuple[tuple[int | float, int | float], ...]): the longitude and latitude
                positions for the added feet (i.e. ((lon1, lat1), (lon2, lat2))).

        Returns:
            coordinates.SkyCoord: the SkyCoord for the feet.
        """

        # FEET setup
        feet_pos = np.empty((3, 2), dtype=np.float64)
        feet_pos[0, :] = np.array([lon_lat[0][0], lon_lat[1][0]])
        feet_pos[1, :] = np.array([lon_lat[0][1], lon_lat[1][1]])
        feet_pos[2, :] = self.solar_r

        # FEET create
        feet = astropy.coordinates.SkyCoord(
            feet_pos[0, :] * u.deg,
            feet_pos[1, :] * u.deg,
            feet_pos[2, :] * u.km,
            frame=sunpy.coordinates.frames.HeliographicCarrington,
        )
        cartesian_feet = feet.represent_as(astropy.coordinates.CartesianRepresentation)
        feet = astropy.coordinates.SkyCoord(
            cartesian_feet,
            frame=feet.frame,
            representation_type='cartesian',
        )
        return feet

    @Decorators.running_time
    def _create(self) -> None:
        """
        Main function that encapsulates the file creation and closing with a with statement.
        """

        with h5py.File(os.path.join(self._paths['save'], self.filename), 'w') as H5PYFile:

            # METADATA global
            self._foundation(H5PYFile)

            # DATA raw
            self._raw_group(H5PYFile)

            # DATA filtered
            self._filtered_group(H5PYFile)

            # DATA integrated
            self._integrated_group(H5PYFile)

            # DATA polynomial
            if self._polynomial_order: self._polynomial_group(H5PYFile)

    def _foundation(self, H5PYFile: h5py.File) -> None:
        """
        For the main file metadata before getting to the HDF5 datasets and groups.

        Args:
            H5PYFile (h5py.File): the HDF5 file.
        """

        description = (
            "Contains the data cubes for the Solar Rainbow event gotten from the intersection of "
            "masks gotten from SDO and STEREO images.The SDO masks were created from an automatic "
            "code created by Dr. Elie Soubrie, while the STEREO masks where manually created by "
            "Dr. Karine Bocchialini by visual interpretation of the 30.4nm STEREO B acquisitions."
            "\nNew values for the feet where added to help for a curve fitting of the filament. "
            "These were added by looking at the STEREO B 30.4nm images as the ends of the "
            "filament are more visible. Hence, the feet are not actually visible in the initial "
            "masks.\nExplanation on what each HDF5 group or dataset represent is given in the "
            "corresponding 'description' attribute."
        )
        metadata = self.main_metadata()
        metadata['description'] += description

        # RUN information
        feet = self._get_run_information()

        # UPDATE file
        self.add_dataset(H5PYFile, metadata)
        self.add_dataset(H5PYFile, self._dx.dictionary, 'dx')
        self.add_group(H5PYFile, self._sdo.dictionary, 'SDO')
        self.add_group(H5PYFile, self._stereo.dictionary, 'STEREO')
        self.add_group(H5PYFile, run_info, 'Feet')



    @Decorators.running_time
    def _raw_group(self, H5PYFile: h5py.File) -> None:
        """
        todo update docstring
        To create the initial h5py.Group object; where the raw data (with/without feet and/or in
        Carrington Heliographic Coordinates).

        Args:
            H5PYFile (h5py.File): the opened file pointer.
            borders (dict[str, dict[str, str | float]]): the border info (i.e. x_min, etc.) for the
                given data.
        """

        # DATA
        data = self._raw_cubes()

        # GROUP create
        group = H5PYFile.create_group('Raw')
        group.attrs['description'] = (
            "The filament voxels in sparse COO format (i.e. with a coords and values arrays) of "
            "the initial cubes gotten from Dr. Karine Bocchialini's work.\nFurthermore, the "
            "necessary information to be able to position the filament relative to the Sun are "
            "also available. Both cubes, with or without feet, could be inside this group."
        )

        # GROUP raw cubes
        group = self.add_cube(group, data, 'Raw cubes', border=self._border)
        group['Raw cubes'].attrs['description'] = (
            "The initial voxel data in COO format without the feet for the polynomial."
        )
        group['Raw cubes/values'].attrs['description'] = (
            "The values for each voxel as a 1D numpy array, in the same order than the "
            "coordinates given in the 'coords' group.\nEach specific bit set to 1 in these uint8 "
            "values represent a specific information on the voxel. Hence, you can easily filter "
            "these values given which bit is set to 1.\nThe value information is as follows:\n"
            "-0b" + "0" * 7 + "1 represents the intersection between the STEREO and SDO point of "
            "views regardless if the voxel is a duplicate or not.\n"
            "-0b" + "0" * 6 + "10 represents the no duplicates regions from STEREO's point of "
            "view.\n"
            "-0b" + "0" * 5 + "100 represents the no duplicates regions from SDO's point of "
            "view.\n"
            "-0b" + "0" * 4 + "1000 represents the no duplicates data from STEREO's point of "
            "view. This takes into account if a region has a bifurcation.\n"
            "-0b0001" + "0" * 4 + " represents the no duplicates data from SDO's point of view. "
            "This takes into account if a region has a bifurcation.\n"
            "-0b001" + "0" * 5 + " gives out the feet positions.\n"
            "It is important to note the difference between the second/third bit being set to 1 "
            "or the fourth/fifth bit being set to 1. For the fourth and fifth bit, the definition "
            "for a duplicate is more strict. It also takes into account if, in the same region "
            "(i.e. block of voxels that are in contact), there is a bifurcation. If each branch "
            "of the bifurcation can be duplicates, then both branches are taken out (not true for "
            "the second/third bits as the duplicate treatment is done region by region.\n"
            "Furthermore, it is of course also possible to mix and match to get more varied "
            "datasets, e.g. -0b00011000 represents the no duplicates data."
        )

        if not self._no_feet:
            # GROUP raw cubes with feet
            data, borders = self._with_feet(data, borders)
            group = self.add_cube(group, data, 'Raw cubes with feet', border=borders)
            group['Raw cubes with feet'].attrs['description'] = (
                'The initial raw data in COO format with the feet positions added.'
            )
            group['Raw cubes with feet/values'].attrs['description'] = (
                group['Raw cubes/values'].attrs['description']
            )

    @Decorators.running_time
    def _filtered_group(
            self,
            H5PYFile: h5py.File,
            borders: dict[str, dict[str, str | float]],
        ) -> None:
        """
        To filter the data and save it with feet.

        Args:
            H5PYFile (h5py.File): the file object.
            borders (dict[str, dict[str, str | float]]): the border information.
        """

        # GROUP create
        group = H5PYFile.create_group('Filtered')
        group.attrs['description'] = (
            "This group is based on the data from the 'Raw' HDF5 group. It is made up of already "
            "filtered data for easier use later but also to be able to add a weight to the feet. "
            "Hence, the polynomial data for each filtered data group is also available."
        )

        # DATA
        data = self._get_COO(H5PYFile, f'Raw/Raw cubes').astype(np.uint8)

        for option in self._feet_options:
            # ADD all data
            new_borders = borders.copy()
            filtered_data = (data & 0b00000001).astype(np.uint8)
            if option != '': filtered_data, new_borders = self._with_feet(filtered_data, borders)
            group = self.add_cube(
                group=group,
                data=filtered_data,
                data_name=f'All data{option}',
                values=1 if option=='' else None,
                border=new_borders,
            )
            group[f'All data{option}'].attrs['description'] = (
                f"All data, i.e. the 0b00000001 filtered data{option}. Hence, the data represents "
                "the intersection between the STEREO and SDO point of views.\n"
                + (
                    f"The feet are saved with a value corresponding to 0b00100000."
                    if option != '' else ''
                )
            )

            # ADD no duplicates
            filtered_data = ((data & 0b00011000) == 0b00011000).astype(np.uint8)
            if option != '': filtered_data, new_borders = self._with_feet(filtered_data, borders)
            group = self.add_cube(
                group=group,
                data=filtered_data,
                data_name=f'No duplicates{option}',
                values=1 if option=='' else None,
                border=new_borders,
            )
            group[f'No duplicates{option}'].attrs['description'] = (
                f"The new no duplicates data, i.e. the 0b00011000 filtered data{option}. Hence, "
                "the data represents all the data without any of the duplicates. Even the "
                "bifurcations are taken into account. No duplicates should exist in this "
                "filtering.\n"
                + (
                    f"The feet are saved with a value corresponding to 0b00100000."
                    if option != '' else ''
                )
            )

            # ADD SDO los data
            if option != '': continue
            filtered_data = ((data & 0b10000000) == 0b10000000).astype(np.uint8)
            group = self.add_cube(
                group=group,
                data=filtered_data,
                data_name=f'SDO line of sight',
                values=1,
                border=new_borders,
            )
            group[f'SDO line of sight'].attrs['description'] = (
                "The SDO line of sight data, i.e. the 0b01000000 filtered data. Hence, this data "
                "represents what is seen by SDO if represented in 3D inside the space of the "
                "rainbow cube data. The limits of the borders are defined in the .save IDL code "
                "named new_toto.pro created by Dr. Frederic Auchere."
            )

            # ADD STEREO los data
            filtered_data = ((data & 0b01000000) == 0b01000000).astype(np.uint8)
            group = self.add_cube(
                group=group,
                data=filtered_data,
                data_name=f'STEREO line of sight',
                values=1,
                border=new_borders,
            )
            group[f'STEREO line of sight'].attrs['description'] = (
                "The STEREO line of sight data, i.e. the 0b01000000 filtered data. Hence, this "
                "data represents what is seen by STEREO if represented in 3D inside the space of "
                "the rainbow cube data. The limits of the borders are defined in the .save IDL "
                "code named new_toto.pro created by Dr. Frederic Auchere."
            )

    @Decorators.running_time
    def _integrated_group(
            self,
            H5PYFile: h5py.File,
            borders: dict[str, dict[str, str | float]],
        ) -> None:
        """
        To integrate the data and save it inside a specific HDF5 group.

        Args:
            H5PYFile (h5py.File): the HDF5 file.
            borders (dict[str, dict[str, str | float]]): the border information.
        """

        # GROUP setup
        group = H5PYFile.create_group('Time integrated')
        group.attrs['description'] = (
            "This group has already time integrated data for some of the main data filtering.\n"
            "This was created for ease of use when further analyzing the structures."
        )

        # OPTIONs
        data_options = [
            f'{data_type}{feet}'
            for data_type in ['All data', 'No duplicates']
            for feet in self._feet_options
        ]

        for option in data_options:
            # GROUP create
            inside_group = group.create_group(option)
            inside_group.attrs['description'] = (
                f"This group only contains {option.lower()} time integrated data.\n"
                f"To get border info, please refer to the Filtered/{option} data group."
                + (
                    "Furthermore, the feet are saved with values equal to 0b00100000."
                    if 'with feet' in option else ''
                )
            )

            # INTEGRATION full
            group_name = 'Full integration'
            data, new_borders = self._full_integration(
                H5PYFile=H5PYFile,
                path_data=f'Filtered/{option}',
                borders=borders,
            )

            # ADD data
            inside_group = self.add_cube(
                group=inside_group,
                data=data,
                data_name=group_name,
                values=None if 'with feet' in option else 1,
                border=new_borders,
            )
            inside_group[group_name].attrs['description'] = (
                f"This group contains the {option.lower()} data fully integrated."
            )

            # INTEGRATION time dependent
            for integration_time in self._integration_time:
                # INTEGRATION setup
                time_hours = int(integration_time / 3600)
                group_name = f'Time integration of {time_hours} hours'

                # DATA
                data, new_borders = self._time_integration(
                    H5PYFile=H5PYFile,
                    path_data=f'Filtered/{option}',
                    time=integration_time,
                    borders=borders, 
                )

                # ADD data
                inside_group = self.add_cube(
                    group=inside_group,
                    data=data,
                    data_name=group_name,
                    values=None if 'with feet' in option else 1,
                    border=new_borders,
                )
                inside_group[group_name].attrs['description'] = (
                    f"This group contains the {option.lower()} data integrated on {time_hours} "
                    "hours intervals."
                )

    def _full_integration(
            self,
            H5PYFile: h5py.File,
            path_data: str,
            borders: dict[str, dict[str, str | float]],
        ) -> tuple[sparse.COO, dict[str, dict[str, str | float]]]:
        """
        To integrate all the data from a given data group.

        Args:
            H5PYFile (h5py.File): the HDF5 file.
            path_data (str): the path to the data group to be integrated.
            borders (dict[str, dict[str, str | float]]): the border information.

        Returns:
            tuple[sparse.COO, dict[str, dict[str, str | float]]]: the integrated data and the new
                corresponding data borders.
        """

        # DATA
        data = self._get_COO(H5PYFile, path_data.removesuffix(' with feet'))

        # INTEGRATION full
        integration = sparse.COO.any(data, axis=0)
        return integration, borders  # ? is the border choice the right one ?

    @Decorators.running_time
    def _time_integration(
            self,
            H5PYFile: h5py.File,
            path_data: str,
            time: int,
            borders: dict[str, dict[str, str | float]],
        ) -> tuple[sparse.COO, dict[str, dict[str, str | float]]]:
        """
        # todo update docstring
        Gives the time integration of all the data for a given time interval in seconds.

        Args:
            H5PYFile (h5py.File): the HDF5 file.
            path_data (str): the path to the data group to be integrated.
            time (int): the integration time (in seconds).
            borders (dict[str, dict[str, str | float]]): the border information.

        Returns:
            tuple[sparse.COO, dict[str, dict[str, str | float]]]: the integration data and the new
                corresponding data borders.
        """

        # DATA path
        filepath = os.path.join(self._paths['save'], self.filename)

        # FLUSH to make written data visible
        H5PYFile.flush()

        # MULTIPROCESSING setup
        manager = mp.Manager()
        input_queue = manager.Queue()
        output_queue = manager.Queue()
        for i in range(self._max_len): input_queue.put((i, time))
        for _ in range(self._nb_processes): input_queue.put(None)

        # RUN processes
        processes: list[mp.Process] = cast(list[mp.Process], [None] * self._nb_processes)
        for i in range(self._nb_processes):
            p = mp.Process(
                target=self._time_integration_sub,
                kwargs={
                    'input_queue': input_queue,
                    'output_queue': output_queue,
                    'filepath': filepath,
                    'path_data': path_data,
                    'dates_seconds': self._dates_seconds,
                },
            )
            p.start()
            processes[i] = p
        for p in processes: p.join()

        # RESULTs formatting 
        data_list: list[sparse.COO] = cast(list[sparse.COO], [None] * self._max_len)
        while not output_queue.empty():
            identification, result = output_queue.get()
            data_list[identification] = result
        data: sparse.COO = cast(sparse.COO, sparse.stack(data_list, axis=0).astype('uint8'))

        # BORDERs update
        if 'with feet' in path_data:
            data, new_borders = self._with_feet(data, borders)
        else: 
            new_borders = borders.copy()
        return data, new_borders

    @staticmethod
    def _time_integration_sub(
            input_queue: QueueType[tuple[int, int] | None],
            output_queue: QueueType[tuple[int, sparse.COO]],
            filepath: str,
            path_data: str,
            dates_seconds: list[int],
        ) -> None:
        """
        To multiprocess the time integration of the cubes. This does it for each given date.

        Args:
            input_queue (QueueType[tuple[int, int] | None]): the input arguments in a
                mp.Manager.Queue().
            output_queue (QueueType[tuple[int, sparse.COO]]): the results in a np.Manager.Queue().
            filepath (str): the path to the HDF5 file.
            path_data (str): the path to the data group to be integrated.
            dates_seconds (list[int]): the cumulative date corresponding to each cube (in seconds).
        """

        # DATA fetch
        with h5py.File(filepath, 'r', locking=False) as H5PYFile:
            data = Create._get_COO(H5PYFile, path_data.removesuffix(' with feet'))

        while True:
            # CHECK queue
            arguments = input_queue.get()
            if arguments is None: return
            index, integration_time = arguments
            date = dates_seconds[index]

            date_min = date - integration_time / 2.
            date_max = date + integration_time / 2.

            # RESULTs save
            chunk = Create._cube_integration(data, date_max, date_min, dates_seconds)
            output_queue.put((index, chunk))

    @staticmethod
    def _cube_integration(
            data: sparse.COO,
            date_max: float,
            date_min: float,
            dates: list[int],
        ) -> sparse.COO:
        """
        To integrate the date cubes given the max and min date (in seconds) for the integration
        limits.

        Args:
            data (sparse.COO): the data to integrate.
            date_max (float): the maximum date (in seconds) for he integration.
            date_min (float): the minimum date (in seconds) for the integration.
            dates (list[int]): the dates of the cubes in seconds.

        Returns:
            sparse.COO: the integrated cubes.
        """

        chunk = []
        for date, cube in zip(dates, data):  #type:ignore

            if date < date_min:
                continue
            elif date <= date_max:
                chunk.append(cube)
            else:
                break

        # CHECK if empty
        if chunk == []:
            return sparse.COO(coords=[], data=[], shape=data.shape[1:]).astype('uint8')
        elif len(chunk) == 1:
            return chunk[0]
        else:
            COO: sparse.COO = cast(sparse.COO, sparse.stack(chunk, axis=0))
            return sparse.COO.any(COO, axis=0)

    @staticmethod
    def _get_COO(H5PYFile: h5py.File, group_path: str) -> sparse.COO:
        """
        To get the sparse.COO object from the corresponding coords and values.

        Args:
            H5PYFile (h5py.File): the file object.
            group_path (str): the path to the group where the data is stored.

        Returns:
            sparse.COO: the corresponding sparse data.
        """

        data_coords: np.ndarray = cast(h5py.Dataset, H5PYFile[group_path + '/coords'])[...]
        data_data: np.ndarray = cast(h5py.Dataset, H5PYFile[group_path + '/values'])[...]
        data_shape = np.max(data_coords, axis=1) + 1
        result = sparse.COO(coords=data_coords, data=data_data, shape=data_shape)
        return result

    @Decorators.running_time
    def _polynomial_group(self, H5PYFile: h5py.File) -> None:
        """
        To add the polynomial information to the file.

        Args:
            H5PYFile (h5py.File): the file object.
        """

        # OPTIONs
        data_options = [
            f'{data_type}{feet}'
            for data_type in ['All data', 'No duplicates']
            for feet in self._feet_options
        ]

        sub_options = [
            f'/Time integration of {int(time / 3600)} hours'
            for time in self._integration_time
        ] + ['/Full integration']

        # INTEGRATED data
        main_path_2 = 'Time integrated/'
        for main_option in data_options:
            for sub_option in sub_options:
                group_path = main_path_2 + main_option + sub_option
                data = self._get_COO(H5PYFile, group_path).astype(np.uint16)

                # ADD polynomial
                self._add_polynomial(cast(h5py.Group, H5PYFile[group_path]), data)

    @Decorators.running_time
    def _raw_cubes(self) -> sparse.COO:
        """
        To get the initial raw cubes as a sparse.COO object.

        Returns:
            sparse.COO
                The raw cubes.
        """

        # SETUP multiprocessing
        cube_nb = len(self._cube_numbers)
        processes_nb = min(self._processes, cube_nb)
        manager = mp.Manager()
        input_queue = manager.Queue()
        output_queue = manager.Queue()

        # INPUT populate
        for number in self._cube_numbers:  #todo could change it to just an int given how data is now setup
            input_queue.put((
                number,
                os.path.join(self._paths['cubes'], f'cube{number:03d}.save'),
            ))
        for _ in range(processes_nb): input_queue.put(None)

        # RUN processes
        processes: list[mp.Process] = [None] * processes_nb  #type:ignore
        for i in range(processes_nb): 
            p = mp.Process(
                target=self._raw_cubes_sub,
                args=(input_queue, output_queue),
            )
            p.start()
            processes[i] = p
        for p in processes: p.join()

        # RESULTs formatting
        rawCubes_list: list[sparse.COO] = [None] * self._max_len  #type:ignore
        while not output_queue.empty():
            identifier, result = output_queue.get()
            rawCubes_list[identifier] = result

        # FILL NoneTypes
        rawCubes_list = [
            sparse.COO(
                coords=[],
                data=[],
                shape=rawCubes_list[self._cube_numbers[0]].shape,
            ).astype(np.uint8)
            if cube is None else cube  
            for cube in rawCubes_list
        ]
        rawCubes: sparse.COO = sparse.stack(rawCubes_list, axis=0)
        return rawCubes

    @staticmethod
    def _raw_cubes_sub(
            input_queue: QueueType[tuple[int, str] | None],
            output_queue: QueueType[tuple[int, sparse.COO]],
        ) -> None:
        """
        To get the raw data from each cube.

        Args:
            input_queue (QueueType[tuple[int, str] | None]): the input data (identifier, filepath)
                for each cube.
            output_queue (QueueType[tuple[int, sparse.COO]]): the output data (identifier, data)
                for each cube.
        """

        while True:

            # CHECK inputs
            args = input_queue.get()
            if args is None: return
            cube_number, filepath = args

            # DATA import
            data = scipy.io.readsav(filepath)
            cube: np.ndarray = data.cube.astype(np.uint8)

            # CHECK keywords
            if ('cube1' in data): cube += data.cube1.astype(np.uint8) * 0b01000000
            if ('cube2' in data): cube += data.cube2.astype(np.uint8) * 0b10000000

            # SAVE
            result = np.transpose(cube, (2, 1, 0))
            output_queue.put((cube_number, Create._sparse_data(result)))

    @staticmethod
    def _sparse_data(cubes: np.ndarray) -> sparse.COO:
        """
        Changes data to a sparse representation.

        Args:
            cubes (np.ndarray): the initial array.

        Returns:
            sparse.COO: the corresponding sparse COO array.
        """

        sparse_cubes = sparse.COO(cubes)
        # the .to_numpy() method wasn't used as the idx_type argument isn't working properly
        sparse_cubes.coords = sparse_cubes.coords.astype(np.uint16)  # to save RAM
        return sparse_cubes

    def _add_polynomial(self, group: h5py.Group, data: sparse.COO) -> None:
        """
        To add to an h5py.Group, the polynomial curve and parameters given the data to fit.

        Args:
            group (h5py.Group): the group in which an polynomial group needs to be added.
            data (sparse.COO): the data to fit.

        Returns:
            h5py.Group: the updated group.
        """

        polynomial_kwargs = {
            'data': data, 
            'feet_sigma': self._feet_sigma,
            'south_sigma': self._south_leg_sigma,
            'leg_threshold': self._leg_threshold,
            'processes': self._processes,  # ? why not nb_processes and processes ???
            'precision_nb': self._polynomial_points,
            'verbose': self._verbose,
            'flush': self._flush,
        }

        # N-ORDERs 
        for n_order in self._polynomial_order:
            instance = Polynomial(order=n_order, **polynomial_kwargs)

            info = instance.get_information()
            self.add_group(group, info, f'{n_order}th order polynomial')

    def _with_feet(
            self,
            data: sparse.COO,
            borders: dict[str, dict[str, str | float]],
        ) -> tuple[sparse.COO, dict[str, dict[str, str | float]]]:
        """
        Adds feet to a given initial cube index data as a sparse.COO object.

        Args:
            data (sparse.COO): the data to add feet to.
            borders (dict[str, dict[str, str | float]]): the initial data borders.

        Returns:
            tuple[sparse.COO, dict[str, dict[str, str | float]]]: the new_data with feet and the
                corresponding borders data and metadata.
        """

        # CHEAT type checking
        borders: dict[str, dict[str, float]] = cast(dict[str, dict[str, float]], borders)

        # COORDs feet
        x = self._feet.cartesian.x.to(u.km).value
        y = self._feet.cartesian.y.to(u.km).value
        z = self._feet.cartesian.z.to(u.km).value
        positions = np.stack([x, y, z], axis=0)

        # BORDERs update
        x_min, y_min, z_min = np.min(positions, axis=1) 
        x_min: float = x_min if x_min <= borders['xt_min']['data'] else borders['xt_min']['data']
        y_min: float = y_min if y_min <= borders['yt_min']['data'] else borders['yt_min']['data']
        z_min: float = z_min if z_min <= borders['zt_min']['data'] else borders['zt_min']['data']
        new_borders = self.create_borders((x_min, y_min, z_min))

        # COORDs feet indexes
        positions[0, :] -= borders['xt_min']['data']
        positions[1, :] -= borders['yt_min']['data']
        positions[2, :] -= borders['zt_min']['data']
        positions /= self._dx['data']
        positions = np.round(positions).astype(np.int32)

        # CUBEs setup
        init_coords = data.coords
        # (x, y, z) -> (t, x, y, z)
        feet = np.hstack([
            np.vstack((np.full((1, 2), time), positions))
            for time in range(self._max_len)
        ])

        # ADD feet
        init_coords = np.hstack([init_coords, feet]).astype(np.int32)

        # INDEXEs positive
        x_min, y_min, z_min = np.min(positions, axis=1).astype(int)  
        if x_min < 0: init_coords[1, :] -= x_min
        if y_min < 0: init_coords[2, :] -= y_min  # ? not sure what I meant there
        if z_min < 0: init_coords[3, :] -= z_min

        # COO
        shape = np.max(init_coords, axis=1) + 1
        feet_values = np.repeat(np.array([0b00100000], dtype=np.uint8), self._max_len * 2)
        values = np.concatenate([data.data, feet_values], axis=0)
        data = sparse.COO(coords=init_coords, data=values, shape=shape).astype(np.uint8)
        return data, new_borders
