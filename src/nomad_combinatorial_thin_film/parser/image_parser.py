import logging
from pathlib import Path
from typing import TYPE_CHECKING

from nomad.parsing.parser import MatchingParser

import nomad_combinatorial_thin_film.plugin.utils as plugin_utils
from nomad_combinatorial_thin_film.parser.utils import (
    find_image_folders,
    parse_image_folder,
)
from nomad_combinatorial_thin_film.plugin.image_plugin import ImageDataset

if TYPE_CHECKING:
    from nomad.datamodel.datamodel import EntryArchive

logger_module = logging.getLogger(__name__)


def build_image_dataset(
    data_root: Path,
    log,
    upload_root: Path | None = None,
) -> ImageDataset | None:
    """Build an RGB image dataset from extracted metadata and PNG files."""
    try:
        dataset = ImageDataset()
        dataset.name = f'RGB Image Dataset from {data_root.name}'

        experiments = []

        for image_folder in find_image_folders(data_root):
            experiment = parse_image_folder(
                image_folder,
                data_root,
                log,
                upload_root=upload_root,
            )

            if experiment is not None:
                experiments.append(experiment)

        dataset.measurements = experiments
        dataset.figures = plugin_utils.collect_image_dataset_figures(experiments)

        if not experiments:
            log.warning('No valid RGB image measurements found in %s', data_root)

        return dataset

    except Exception:
        log.error(
            'Error parsing RGB image archive: %s',
            data_root,
            exc_info=True,
        )
        return None


class DataRootParser(MatchingParser):
    """Parser for extracted RGB image data."""

    def parse(
        self,
        mainfile: str,
        archive: 'EntryArchive',
        logger=None,
        child_archives=None,
    ) -> None:
        log = logger or logger_module
        data_root = Path(mainfile).parent

        log.info('Parsing RGB image data: %s', data_root)

        dataset = build_image_dataset(data_root, log)

        if dataset is None:
            return

        archive.data = dataset

        log.info(
            'Created RGB image dataset with %d measurements',
            len(dataset.measurements),
        )