#
# Copyright The NOMAD Authors.
#
# This file is part of NOMAD. See https://nomad-lab.eu for further info.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#

from pathlib import Path
from typing import TYPE_CHECKING

from nomad.datamodel.data import ArchiveSection
from nomad.datamodel.metainfo.action import ActionSection
from nomad.datamodel.metainfo.annotations import ELNAnnotation, SectionProperties
from nomad.datamodel.metainfo.eln import ElnParserSection
from nomad.datamodel.metainfo.plot import PlotSection
from nomad.metainfo import Package, Quantity, Section, SubSection

import nomad_combinatorial_thin_film.plugin.utils as plu
from nomad_combinatorial_thin_film.categories import Uppsala
from nomad_combinatorial_thin_film.plugin.eln_utils import (
    replace_section_data,
)

if TYPE_CHECKING:
    from nomad.datamodel.datamodel import EntryArchive
    from structlog.stdlib import BoundLogger

m_package = Package(
    name='Image Analysis Schema',
    description='Schema for storing image analysis results and metadata in NOMAD.',
    categories=[Uppsala],
)


class BoundingBox(ArchiveSection):
    """
    Bounding box definition for the region of interest.
    Represents the rectangular boundaries of a circular ROI.
    """

    m_def = Section(
        a_eln=ELNAnnotation(
            properties=SectionProperties(
                order=[
                    'x_min',
                    'y_min',
                    'x_max',
                    'y_max',
                    'width',
                    'height',
                ],
            ),
        ),
    )

    x_min = Quantity(
        type=int,
        description='Minimum X coordinate (left edge) in pixels',
        a_eln={
            'component': 'NumberEditQuantity',
        },
    )

    y_min = Quantity(
        type=int,
        description='Minimum Y coordinate (top edge) in pixels',
        a_eln={
            'component': 'NumberEditQuantity',
        },
    )

    x_max = Quantity(
        type=int,
        description='Maximum X coordinate (right edge) in pixels',
        a_eln={
            'component': 'NumberEditQuantity',
        },
    )

    y_max = Quantity(
        type=int,
        description='Maximum Y coordinate (bottom edge) in pixels',
        a_eln={
            'component': 'NumberEditQuantity',
        },
    )

    width = Quantity(
        type=int,
        description='Width of bounding box in pixels',
        a_eln={
            'component': 'NumberEditQuantity',
        },
    )

    height = Quantity(
        type=int,
        description='Height of bounding box in pixels',
        a_eln={
            'component': 'NumberEditQuantity',
        },
    )

    def normalize(self, archive: 'EntryArchive', logger: 'BoundLogger') -> None:
        """Normalize the bounding box."""
        super().normalize(archive, logger)


class RegionOfInterest(ArchiveSection):
    """
    Circular region of interest (ROI) information.
    Defines the area of interest in the image with center, radius, and bounding box.
    """

    m_def = Section(
        a_eln=ELNAnnotation(
            properties=SectionProperties(
                order=[
                    'center_x_px',
                    'center_y_px',
                    'radius_px',
                    'square_crop_size_px',
                    'bounding_box',
                ],
            ),
        ),
    )

    center_x_px = Quantity(
        type=float,
        description='X coordinate of circle center in pixels',
        a_eln={
            'component': 'NumberEditQuantity',
        },
    )

    center_y_px = Quantity(
        type=float,
        description='Y coordinate of circle center in pixels',
        a_eln={
            'component': 'NumberEditQuantity',
        },
    )

    radius_px = Quantity(
        type=float,
        description='Radius of the circular ROI in pixels',
        a_eln={
            'component': 'NumberEditQuantity',
        },
    )

    square_crop_size_px = Quantity(
        type=int,
        description='Size of the square crop around the circle in pixels',
        a_eln={
            'component': 'NumberEditQuantity',
        },
    )

    bounding_box = SubSection(
        section_def=BoundingBox,
        description='Bounding box coordinates for the ROI',
    )

    def normalize(self, archive: 'EntryArchive', logger: 'BoundLogger') -> None:
        """Normalize the region of interest."""
        super().normalize(archive, logger)


class ImageDimensions(ArchiveSection):
    """
    Image dimension and shape information.
    Contains the resolution, number of color channels, and pixel value range.
    """

    m_def = Section(
        a_eln=ELNAnnotation(
            properties=SectionProperties(
                order=[
                    'height',
                    'width',
                    'channels',
                    'bit_depth',
                    'is_color',
                    'pixel_value_min',
                    'pixel_value_max',
                ],
            ),
        ),
    )

    height = Quantity(
        type=int,
        description='Image height (number of rows) in pixels',
        a_eln={
            'component': 'NumberEditQuantity',
        },
    )

    width = Quantity(
        type=int,
        description='Image width (number of columns) in pixels',
        a_eln={
            'component': 'NumberEditQuantity',
        },
    )

    channels = Quantity(
        type=int,
        description='Number of color channels (e.g., 3 for RGB)',
        a_eln={
            'component': 'NumberEditQuantity',
        },
    )

    bit_depth = Quantity(
        type=int,
        description='Bit depth of the image pixels',
        a_eln={
            'component': 'NumberEditQuantity',
        },
    )

    is_color = Quantity(
        type=bool,
        description='Whether the image is color (True) or grayscale (False)',
        a_eln={
            'component': 'BoolEditQuantity',
        },
    )

    pixel_value_min = Quantity(
        type=int,
        description='Minimum pixel value in the image',
        a_eln={
            'component': 'NumberEditQuantity',
        },
    )

    pixel_value_max = Quantity(
        type=int,
        description='Maximum pixel value in the image',
        a_eln={
            'component': 'NumberEditQuantity',
        },
    )

    def normalize(self, archive: 'EntryArchive', logger: 'BoundLogger') -> None:
        """Normalize the image dimensions."""
        super().normalize(archive, logger)


class ImageMetadata(ArchiveSection):
    """
    Acquisition settings and metadata for the image.
    Contains camera settings like exposure time, gain, and bit depth.
    """

    m_def = Section(
        a_eln=ELNAnnotation(
            properties=SectionProperties(
                order=[
                    'timestamp',
                    'shape',
                    'exposure_ms',
                    'gain',
                    'bit_depth',
                    'is_color',
                    'min',
                    'max',
                ],
            ),
        ),
    )

    timestamp = Quantity(
        type=str,
        description='Timestamp when the image was acquired (ISO format or custom format)',
        a_eln={
            'component': 'StringEditQuantity',
        },
    )

    shape = Quantity(
        type=int,
        shape=['*'],
        description='Shape of the image array (e.g., [height, width, channels])',
        a_eln={
            'component': 'NumberEditQuantity',
        },
    )

    exposure_ms = Quantity(
        type=float,
        description='Exposure time in milliseconds',
        a_eln={
            'component': 'NumberEditQuantity',
            'defaultDisplayUnit': 'millisecond',
        },
        unit='millisecond',
    )

    gain = Quantity(
        type=float,
        description='Camera gain setting (typically 0-100)',
        a_eln={
            'component': 'NumberEditQuantity',
        },
    )

    bit_depth = Quantity(
        type=int,
        description='Bit depth of the image (e.g., 8-bit, 12-bit)',
        a_eln={
            'component': 'NumberEditQuantity',
        },
    )

    is_color = Quantity(
        type=bool,
        description='Whether the image is color (True) or grayscale (False)',
        a_eln={
            'component': 'BoolEditQuantity',
        },
    )

    min = Quantity(
        type=float,
        description='Minimum pixel value in the image',
        a_eln={
            'component': 'NumberEditQuantity',
        },
    )

    max = Quantity(
        type=float,
        description='Maximum pixel value in the image',
        a_eln={
            'component': 'NumberEditQuantity',
        },
    )

    def normalize(self, archive: 'EntryArchive', logger: 'BoundLogger') -> None:
        """Normalize the image metadata."""
        super().normalize(archive, logger)


class ImageVisualization(ArchiveSection):
    """
    Image visualization section containing PNG preview for display.
    Stores the converted image file for viewing in the GUI.
    The image_file path will be rendered as an image in NOMAD's ELN interface.
    """

    m_def = Section(
        a_eln=ELNAnnotation(
            properties=SectionProperties(
                order=[
                    'image_file',
                ],
            ),
        ),
    )

    image_file = Quantity(
        type=str,
        description='Path to the PNG preview image file. NOMAD will render this as an image in the GUI.',
        a_eln={
            'component': 'FileEditQuantity',
        },
    )

    def normalize(self, archive: 'EntryArchive', logger: 'BoundLogger') -> None:
        """Normalize image visualization."""
        super().normalize(archive, logger)


class ImageData(PlotSection, ArchiveSection):
    """
    Image data and dimensions information.
    Links to image file and contains dimension metadata.
    """

    m_def = Section(
        a_eln=ELNAnnotation(
            properties=SectionProperties(
                order=[
                    'dimensions',
                    'roi',
                    'visualization',
                    'image_array',
                    'image_preview',
                ],
            ),
        ),
    )

    dimensions = SubSection(
        section_def=ImageDimensions,
        description='Image dimensions and shape.',
    )

    roi = SubSection(
        section_def=RegionOfInterest,
        description='Region of interest information.',
    )

    visualization = SubSection(
        section_def=ImageVisualization,
        description='Image visualization with PNG preview file.',
    )

    image_array = Quantity(
        type=str,
        description='Path to the raw image data file (NPY format).',
        a_eln={
            'component': 'FileEditQuantity',
        },
    )

    image_preview = Quantity(
        type=str,
        description='Path to a PNG preview image generated from the raw image data for visualization.',
        a_eln={
            'component': 'FileEditQuantity',
        },
    )

    def normalize(self, archive: 'EntryArchive', logger: 'BoundLogger') -> None:
        """Normalize image data."""
        super().normalize(archive, logger)

    def create_image_plot(self, npy_path, logger=None) -> None:
        """Create an in-NOMAD Plotly image visualization from the NPY data."""
        self.figures = plu.create_image_plot(
            npy_path,
            roi=self.roi,
            logger=logger,
        )


class ImageExperimentRun(ArchiveSection):
    """
    Represents one image acquisition experiment measurement.
    Contains timestamp, experiment conditions (manifest data), metadata, and image data.
    """

    m_def = Section(
        a_eln=ELNAnnotation(
            properties=SectionProperties(
                order=[
                    'timestamp',
                    'name',
                    'metadata',
                    'image',
                ]
            )
        ),
    )

    timestamp = Quantity(
        type=str,
        description='Timestamp/folder name of the measurement (e.g., 20260323_133255).',
        a_eln={'component': 'StringEditQuantity'},
    )

    name = Quantity(
        type=str,
        description='A descriptive name for the experiment run.',
        a_eln={'component': 'StringEditQuantity'},
    )

    metadata = SubSection(
        section_def=ImageMetadata,
        description='Image acquisition metadata.',
    )

    image = SubSection(
        section_def=ImageData,
        description='Image data and dimensions.',
    )

    def normalize(self, archive: 'EntryArchive', logger: 'BoundLogger') -> None:
        """Normalize the experiment run."""
        super().normalize(archive, logger)


class ImageReloadAction(ActionSection):
    """Button for explicitly reloading source-derived image data."""

    action_trigger = Quantity(
        type=bool,
        description='Replace parsed values with values from the uploaded image files.',
        a_eln={
            'component': 'ActionEditQuantity',
            'label': 'Reload from source',
        },
    )

    def perform_action(self, archive, logger):
        self.m_parent.reload_from_source(archive, logger)


class ImageDataset(PlotSection, ElnParserSection):
    """
    Represents a collection of image experiment measurements.
    Contains multiple ImageExperimentRun entries as subsections.
    """

    m_def = Section(
        categories=[Uppsala],
        a_eln=ELNAnnotation(
            properties=SectionProperties(
                order=[
                    'data_file',
                    'name',
                    'user_notes',
                    'reload_action',
                    'measurements',
                ]
            )
        ),
    )

    name = Quantity(
        type=str,
        description='A descriptive name for the dataset.',
        a_eln={'component': 'StringEditQuantity'},
    )

    data_file = Quantity(
        type=str,
        description='Uploaded source file used to populate this image dataset.',
        a_eln={'component': 'FileEditQuantity'},
    )

    user_notes = Quantity(
        type=str,
        description='User notes preserved when source data is reloaded.',
        a_eln={'component': 'RichTextEditQuantity'},
    )

    source_loaded = Quantity(
        type=bool,
        description='Internal flag indicating that source data was loaded.',
    )

    reload_action = SubSection(section_def=ImageReloadAction)

    measurements = SubSection(
        section_def=ImageExperimentRun,
        description='Collection of image experiment measurements.',
        repeats=True,
    )

    def normalize(self, archive: 'EntryArchive', logger: 'BoundLogger') -> None:
        """Load source data once and refresh plots from the current ELN values."""
        if self.reload_action is None:
            self.reload_action = ImageReloadAction()

        super().normalize(archive, logger)

        if not self.source_loaded:
            self.reload_from_source(archive, logger)
        else:
            self.refresh_plots(archive, logger)

    def reload_from_source(self, archive: 'EntryArchive', logger: 'BoundLogger'):
        """Extract and parse an RGB image archive."""
        if not self.data_file:
            logger.warning('No RGB image archive assigned.')
            return

        if not str(self.data_file).lower().endswith('.rgbzip'):
            logger.error('Only .rgbzip files are supported.')
            return

        from nomad_combinatorial_thin_film.parser.archive_utils import (
            extract_zip_to_upload,
            is_metadata_json,
        )
        from nomad_combinatorial_thin_film.parser.image_parser import (
            build_image_dataset,
        )

        raw_root = Path(archive.m_context.raw_path())

        extracted_files = extract_zip_to_upload(
            archive.m_context,
            self.data_file,
            process_files=False,
        )

        metadata_files = [
            path
            for path in extracted_files
            if is_metadata_json(path.name)
        ]

        png_files = [
            path
            for path in extracted_files
            if path.suffix.lower() == '.png'
        ]

        if not metadata_files:
            logger.error('RGB archive does not contain metadata.json.')
            return

        if not png_files:
            logger.error('RGB archive does not contain a PNG image.')
            return

        # Pair metadata with a PNG from the same archive directory.
        paired_metadata = [
            path
            for path in metadata_files
            if any(png.parent == path.parent for png in png_files)
        ]
        if not paired_metadata:
            logger.error(
                'metadata.json and PNG image must be in the same folder.'
            )
            return

        metadata_path = paired_metadata[0]
        image_folder = metadata_path.parent

        parsed_dataset = build_image_dataset(
            image_folder,
            logger,
            upload_root=raw_root,
        )

        if parsed_dataset is None or not parsed_dataset.measurements:
            logger.error('Could not create an RGB image measurement.')
            return

        replace_section_data(
            self,
            parsed_dataset,
            preserved_names={
                'data_file',
                'source_loaded',
                'user_notes',
                'reload_action',
            },
        )

        self.source_loaded = True
        self.refresh_plots(archive, logger)

    def refresh_plots(self, archive: 'EntryArchive', logger: 'BoundLogger'):
        """Regenerate image previews and dataset figures from current values."""
        raw_root = Path(archive.m_context.raw_path())
        for measurement in self.measurements:
            image = measurement.image
            if image is None:
                continue

            image_path = image.image_array or image.image_preview
            if image_path:
                image.create_image_plot(raw_root / image_path, logger)

        self.figures = plu.collect_image_dataset_figures(self.measurements)


m_package.__init_metainfo__()
