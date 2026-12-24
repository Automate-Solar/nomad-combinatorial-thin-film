from nomad.datamodel.data import ArchiveSection, EntryData
from nomad.datamodel.metainfo.annotations import ELNAnnotation, SectionProperties
from nomad.datamodel.metainfo.plot import PlotSection
from nomad.metainfo import Package, Quantity, Section, SubSection


m_package = Package(
    name='RGB Image Dataset Schema',
    description='Schema for RGB camera images and acquisition metadata.',
)


class RGBCameraMetadata(ArchiveSection):
    """Camera identity and sensor configuration."""

    m_def = Section(
        a_eln=ELNAnnotation(
            properties=SectionProperties(
                order=[
                    'name',
                    'model',
                    'serial_number',
                    'sensor_type',
                    'sensor_width_pixels',
                    'sensor_height_pixels',
                    'bit_depth',
                    'is_color_camera',
                    'color_filter_array_phase',
                ]
            )
        )
    )

    name = Quantity(type=str, a_eln={'component': 'StringEditQuantity'})
    model = Quantity(type=str, a_eln={'component': 'StringEditQuantity'})
    serial_number = Quantity(type=str, a_eln={'component': 'StringEditQuantity'})
    sensor_type = Quantity(type=str, a_eln={'component': 'StringEditQuantity'})

    sensor_width_pixels = Quantity(type=int, a_eln={'component': 'NumberEditQuantity'})
    sensor_height_pixels = Quantity(type=int, a_eln={'component': 'NumberEditQuantity'})
    bit_depth = Quantity(type=int, a_eln={'component': 'NumberEditQuantity'})
    is_color_camera = Quantity(type=bool, a_eln={'component': 'BoolEditQuantity'})
    color_filter_array_phase = Quantity(
        type=str, a_eln={'component': 'StringEditQuantity'}
    )


class RGBAcquisitionMetadata(ArchiveSection):
    """Camera acquisition settings."""

    m_def = Section(
        a_eln=ELNAnnotation(
            properties=SectionProperties(
                order=[
                    'acquisition_timestamp',
                    'instrument_id',
                    'machine_id',
                    'operation',
                    'exposure_time_ms',
                    'requested_exposure_ms',
                    'gain',
                    'black_level',
                    'roi',
                ]
            )
        )
    )

    acquisition_timestamp = Quantity(
        type=str, a_eln={'component': 'StringEditQuantity'}
    )
    instrument_id = Quantity(type=str, a_eln={'component': 'StringEditQuantity'})
    machine_id = Quantity(type=str, a_eln={'component': 'StringEditQuantity'})
    operation = Quantity(type=str, a_eln={'component': 'StringEditQuantity'})

    exposure_time_ms = Quantity(
        type=float,
        unit='millisecond',
        a_eln={'component': 'NumberEditQuantity'},
    )
    requested_exposure_ms = Quantity(
        type=float,
        unit='millisecond',
        a_eln={'component': 'NumberEditQuantity'},
    )
    gain = Quantity(type=float, a_eln={'component': 'NumberEditQuantity'})
    black_level = Quantity(type=float, a_eln={'component': 'NumberEditQuantity'})

    roi = Quantity(
        type=int,
        shape=[4],
        description='Camera ROI: [x_min, y_min, x_max, y_max].',
        a_eln={'component': 'NumberEditQuantity'},
    )


class RGBImageMetadata(ArchiveSection):
    """Properties of the saved PNG image."""

    m_def = Section(
        a_eln=ELNAnnotation(
            properties=SectionProperties(
                order=[
                    'filename',
                    'format',
                    'mode',
                    'width_pixels',
                    'height_pixels',
                    'channels',
                    'shape',
                    'dtype',
                    'bits_per_channel',
                ]
            )
        )
    )

    filename = Quantity(type=str, a_eln={'component': 'StringEditQuantity'})
    format = Quantity(type=str, a_eln={'component': 'StringEditQuantity'})
    mode = Quantity(type=str, a_eln={'component': 'StringEditQuantity'})

    width_pixels = Quantity(type=int, a_eln={'component': 'NumberEditQuantity'})
    height_pixels = Quantity(type=int, a_eln={'component': 'NumberEditQuantity'})
    channels = Quantity(type=int, a_eln={'component': 'NumberEditQuantity'})

    shape = Quantity(
        type=int,
        shape=['*'],
        a_eln={'component': 'NumberEditQuantity'},
    )

    dtype = Quantity(type=str, a_eln={'component': 'StringEditQuantity'})
    bits_per_channel = Quantity(
        type=int, a_eln={'component': 'NumberEditQuantity'}
    )


class RGBImage(ArchiveSection):
    """Image file and its metadata."""

    m_def = Section(
        a_eln=ELNAnnotation(
            properties=SectionProperties(order=['image_file', 'metadata'])
        )
    )

    image_file = Quantity(
        type=str,
        description='PNG image displayed in the ELN.',
        a_eln={'component': 'FileEditQuantity'},
    )

    metadata = SubSection(section_def=RGBImageMetadata)


class ImageDataset(PlotSection, EntryData):
    """One RGB camera acquisition represented as one NOMAD entry."""

    m_def = Section(
        a_eln=ELNAnnotation(
            properties=SectionProperties(
                order=[
                    'name',
                    'experiment_id',
                    'experiment_name',
                    'sample_id',
                    'task_id',
                    'experiment_folder',
                    'acquisition',
                    'camera',
                    'image',
                    'metadata_file',
                    'raw_metadata_json',
                    'user_notes',
                ]
            )
        )
    )

    name = Quantity(type=str, a_eln={'component': 'StringEditQuantity'})
    experiment_id = Quantity(type=str, a_eln={'component': 'StringEditQuantity'})
    experiment_name = Quantity(type=str, a_eln={'component': 'StringEditQuantity'})
    sample_id = Quantity(type=str, a_eln={'component': 'StringEditQuantity'})
    task_id = Quantity(type=str, a_eln={'component': 'StringEditQuantity'})
    experiment_folder = Quantity(
        type=str, a_eln={'component': 'StringEditQuantity'}
    )

    acquisition = SubSection(section_def=RGBAcquisitionMetadata)
    camera = SubSection(section_def=RGBCameraMetadata)
    image = SubSection(section_def=RGBImage)

    metadata_file = Quantity(
        type=str,
        description='Original acquisition metadata JSON file.',
        a_eln={'component': 'FileEditQuantity'},
    )

    raw_metadata_json = Quantity(
        type=str,
        description='Complete original JSON metadata.',
        a_eln={'component': 'StringEditQuantity'},
    )

    user_notes = Quantity(
        type=str,
        a_eln={'component': 'RichTextEditQuantity'},
    )


m_package.__init_metainfo__()