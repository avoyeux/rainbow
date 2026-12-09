"""
To get and process the SDO data and metadata.
"""
from __future__ import annotations

# IMPORTs standard
import multiprocessing as mp
from datetime import datetime, timedelta

# IMPORTs third-party
import astropy
import numpy as np
import sunpy.coordinates
from sitools2 import SdoClientMedoc  # IAS package for the SDO data
from astropy import units as u

# IMPORTs personal
from common import Decorators

# IMPORTs local
from rainbow.config import config

# TYPE ANNOTATIONs
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    # IMPORTs third-party
    import numpy.typing as npt
    from sitools2.clients.sdo_data import SdoData

    # IMPORTs local
    from rainbow.typing import QueueType, CounterType

# API public
__all__ = ['Sdo']

# todo need to change the date filtering as there is a lot of weird cases after 12.07.24T20.04.00
# ! the last todo comment is quite important.



class Sdo:
    """
    To get the SDO acquisitions data and metadata.
    """

    __slots__ = ('_sdo', '_processes', '_positions')

    @Decorators.running_time
    def __init__(
            self,
            processes: int = 1,
            cadence_1min: bool = False,
        ) -> None:
        """
        Fetches and computes the SDO acquisition data and metadata.

        Args:
            processes -- int (default: 1)
                The number of processes to use for the multiprocessing.
            cadence_1min -- bool (default: False)
                Whether to keep only the protuberance dates or all the SDO acquisitions with a
                cadence of 1 minute.
        """

        # CONFIG
        self._processes = processes

        # RANGE
        begin = datetime(2012, 7, 23, 0, 0, 42)
        end = datetime(2012, 7, 25, 12, 0, 0)

        # SETUP
        all_metadata = self._fetch_all_dates(begin, end)
        used_datetimes = self._protuberance_datetimes()

        # RUN
        self._sdo = self._filter_dates(
            begin=begin,
            end=end,
            all_metadata=all_metadata,
            used_datetimes=used_datetimes,
            keep_all=cadence_1min,
        )
        self._positions = self._get_positions()

    @property
    def metadata(self) -> list[SdoData]:
        """
        The SDO metadata.

        Returns:
            list[SdoData]
                The SDO metadata.
        """
        return self._sdo

    @property
    def positions(self) -> npt.NDArray[np.float32]:
        """
        The SDO positions in Cartesian coordinates in the Carrington reference frame.

        Returns:
            npt.NDArray[np.float32]
                The SDO positions of the dates of interest in Cartesian coordinates in the
                Carrington reference frame.
        """
        return self._positions

    def _get_positions(self) -> npt.NDArray[np.float32]:
        """
        Fetches and computes the SDO positions in the Carrington reference frame.

        Returns:
            npt.NDArray[np.float32]
                The SDO positions of the dates of interest in Cartesian coordinates in the
                Carrington reference frame.
        """

        # SETUP
        paths: list[str] = [meta.ias_location for meta in self._sdo]
        positions = np.empty(shape=(len(paths), 3), dtype=np.float32)

        # NO MULTIPROCESSING
        if self._processes < 2:
            for i, path in enumerate(paths): positions[i] = self._get_pos(path)
        # MULTIPROCESSING
        else:
            self._multiprocess(paths, positions)
        return positions

    def _multiprocess(
            self,
            paths: list[str],
            positions: npt.NDArray[np.float32],
        ) -> None:
        """
        Does the multiprocessing to get the SDO positions.

        Args:
            paths -- list[str]
                The server filepaths of the SDO data.
            positions -- npt.NDArray[np.float32]
                Placeholder to fill in the SDO positions. Has shape (len(paths), 3).
        """

        # SETUP multi
        nb_processes = min(self._processes, len(paths))
        counter: CounterType[int] = mp.Value('i', len(paths) - 1)
        manager = mp.Manager()
        queue: QueueType[tuple[int, npt.NDArray[np.float32]]] = manager.Queue()

        # RUN
        processes: list[mp.Process] = [None] * nb_processes  #type:ignore
        for i in range(nb_processes):
            p = mp.Process(
                target=self._single_process,
                kwargs=dict(
                    paths=paths,
                    counter=counter,
                    queue=queue,
                ),
            )
            p.start()
            processes[i] = p
        for p in processes : p.join()

        # GET
        while not queue.empty():
            index, pos = queue.get()
            positions[index] = pos

    @staticmethod
    def _single_process(
            paths: list[str],
            counter: CounterType[int],
            queue: QueueType[tuple[int, npt.NDArray[np.float32]]],
        ) -> None:
        """
        Single process to get the SDO positions.
        """

        while True:
            # NEXT
            with counter.get_lock():
                index = counter.value
                if index < 0: return
                counter.value -= 1

            # RUN
            pos = Sdo._get_pos(paths[index])

            # SAVE
            queue.put((index, pos))

    @staticmethod
    def _get_pos(path: str) -> npt.NDArray[np.float32]:
        """
        Computes the SDO position in Cartesian coordinates in the Carrington reference frame.

        Args:
            path -- str
                The server filepath of the SDO data.

        Returns:
            npt.NDArray[np.float32]
                The position in Cartesian coordinates in the Carrington reference frame.
        """

        # DATA hdu
        header = astropy.io.fits.getheader(path, 1)
        coords = sunpy.coordinates.frames.HeliographicCarrington(
            header['CRLN_OBS'] * u.deg,
            header['CRLT_OBS'] * u.deg,
            header['DSUN_OBS'] * u.m,
            obstime=header['DATE-OBS'],
            observer='self',
        )
        coords = coords.represent_as(astropy.coordinates.CartesianRepresentation)

        # CONVERSION to km
        pos = np.array(
            object=[
                coords.x.to(u.km).value,
                coords.y.to(u.km).value,
                coords.z.to(u.km).value,
            ],
            dtype=np.float32,
        )
        return pos

    def _fetch_all_dates(self, begin: datetime, end: datetime) -> list[SdoData]:
        """
        To fetch the SDO metadata (given the date interval of interest).

        Args:
            begin -- datetime
                The beginning of the date interval of interest.
            end -- datetime
                The end of the date interval of interest.

        Returns:
            list[SdoData]
                The SDO metadata of the dates of interest.
        """

        # SDO client and search
        aia_client = SdoClientMedoc()
        aia_data_list = aia_client.search(
            dates=[begin, end],
            waves=['304'],
            series='aia.lev1',
            cadence=['12s'],
        )
        return [self._no_microseconds(metadata) for metadata in aia_data_list]

    def _protuberance_datetimes(self) -> list[datetime]:
        """
        To get the datetimes of the protuberance data.
        The datetimes are stored in the SDO_timestamps.txt file (path gotten from the config file).

        Returns:
            list[datetime]
                The datetimes of used in the protuberance data.
        """

        # TIMESTAMPs get
        with open(config.file.timestamps, 'r') as files:
            strings = files.read().splitlines()
        dates_list = [s.split(" ; ")[1][:-3] for s in strings]

        # DATETIMEs conversion
        dates_datetime = [datetime.strptime(s, '%Y-%m-%dT%H:%M:%S') for s in dates_list]
        return dates_datetime

    def _filter_dates(
            self,
            begin: datetime,
            end: datetime,
            all_metadata: list[SdoData],
            used_datetimes: list[datetime],
            keep_all: bool = False,
        ) -> list[SdoData]:
        """
        To filter the SDO data to keep only the ones that are needed (i.e. the ones used in the 
        protuberance data).

        Args:
            begin -- datetime
                The beginning of the date interval of interest.
            end -- datetime
                The end of the date interval of interest.
            all_metadata -- list[SdoData]
                The SDO metadata to filter.
            used_datetimes -- list[datetime]
                The datetimes used in the protuberance data.
            keep_all -- bool
                Whether to keep all the SDO dates at a cadence of 1 minute.

        Returns:
            list[SdoData]
                The filtered SDO data.
        """

        # INDEXEs to keep
        used_indexes: list[int] = [None] * len(used_datetimes)  #type:ignore
        for i, used_date in enumerate(used_datetimes):
            for j, metadata in enumerate(all_metadata):
                if metadata.date_obs == used_date: used_indexes[i] = j; break
        keep = sorted(list(set(used_indexes)))

        # ALL 1 min cadence dates
        if keep_all:
            first = datetime(2012, 7, 23, 0, 0, 43)
            # RANGE
            date_range = end - begin
            date_range = int(date_range.total_seconds() // 60) + 1

            new_indexes: list[int] = []
            for i in range(date_range):
                for j, metadata in enumerate(all_metadata):
                    if metadata.date_obs == first + timedelta(minutes=1 * i):
                        new_indexes.append(j)
                        break # ! 20 missing
            keep = sorted(list(set(used_indexes + new_indexes)))
        return [self._fits_location_update(all_metadata[i]) for i in keep]

    def _fits_location_update(self, metadata: SdoData) -> SdoData:
        """
        To change the value of the ias_location attribute so that it points directly to the
        corresponding fits file.

        Args:
            metadata -- SdoData
                The SDO metadata to update.

        Returns:
            SdoData
                The updated SDO metadata.
        """

        metadata.ias_location = metadata.ias_location + '/S00000/image_lev1.fits'
        return metadata

    def _no_microseconds(self, metadata: SdoData) -> SdoData:
        """
        To set the microseconds to 0 from the SDO metadata date_obs.

        Args:
            metadata -- SdoData
                The SDO metadata to set the microseconds to 0.

        Returns:
            SdoData
                The SDO metadata with the microseconds set to 0.
        """

        metadata.date_obs = metadata.date_obs.replace(microsecond=0)  #type:ignore
        return metadata
