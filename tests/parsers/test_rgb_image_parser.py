import io
import json
import logging
import re
import zipfile
from pathlib import Path
from types import SimpleNamespace

from nomad.parsing.parsers import match_parser
from PIL import Image

from nomad_combinatorial_thin_film.parser import image_parser_entry_point
from nomad_combinatorial_thin_film.parser.archive_utils import (
    archive_has_members,
    extract_zip_to_upload,
)
from nomad_combinatorial_thin_film.parser.eln_parser import (
    ArchiveAwareElnMatchingParser,
    PortableElnMatchingParser,
)
from nomad_combinatorial_thin_film.plugin.apps import experiment_app
from nomad_combinatorial_thin_film.plugin.image_plugin import ImageDataset

IMAGE_WIDTH = 4
IMAGE_HEIGHT = 3
RGB_CHANNELS = 3
EXPOSURE_MS = 5.5
REPROCESS_COUNT = 2
IMAGE_SCHEMA = 'nomad_combinatorial_thin_film.plugin.image_plugin.ImageDataset'


class LocalUploadContext:
    def __init__(self, raw_root: Path):
        self.root = raw_root
        self.processed = []

    def raw_path(self):
        return str(self.root)

    def raw_file(self, relative_path, mode):
        path = self.root / Path(str(relative_path).replace('\\', '/'))
        if any(flag in mode for flag in ('w', 'a', '+')):
            path.parent.mkdir(parents=True, exist_ok=True)
        return path.open(mode)

    def process_updated_raw_file(self, relative_path, allow_modify=False):
        self.processed.append(relative_path)


def _rgb_zip(path: Path, directory='rgb', metadata_name='metadata.json'):
    png = io.BytesIO()
    Image.new('RGB', (IMAGE_WIDTH, IMAGE_HEIGHT), (12, 80, 240)).save(
        png, format='PNG'
    )
    with zipfile.ZipFile(path, 'w') as archive:
        archive.writestr(
            f'{directory}/{metadata_name}',
            json.dumps(
                {
                    'acquisition_timestamp': '2026-12-20T13:07:10.647676+01:00',
                    'requested_settings': {
                        'exposure_ms': EXPOSURE_MS,
                        'gain': 5,
                    },
                    'camera': {
                        'bit_depth': 12,
                        'is_color_camera': True,
                        'exposure_time_us': 499995,
                    },
                    'image': {
                        'shape': [IMAGE_HEIGHT, IMAGE_WIDTH, RGB_CHANNELS],
                        'bits_per_channel': 8,
                    },
                }
            ),
        )
        archive.writestr(f'{directory}/camera.png', png.getvalue())


def test_rgbzip_matching_requires_metadata_and_png_in_same_directory(tmp_path):
    valid = tmp_path / 'valid.rgbzip'
    _rgb_zip(valid, metadata_name='EXP_RGB_TEST1_rgb_metadata.json')
    legacy = tmp_path / 'legacy.rgbzip'
    _rgb_zip(legacy)

    invalid = tmp_path / 'split-pair.rgbzip'
    with zipfile.ZipFile(invalid, 'w') as archive:
        archive.writestr('rgb/EXP_RGB_TEST1_rgb_metadata.json', '{}')
        archive.writestr('preview/camera.png', b'png')

    assert archive_has_members(valid, 'image')
    assert archive_has_members(legacy, 'image')
    assert not archive_has_members(invalid, 'image')
    assert re.fullmatch(image_parser_entry_point.mainfile_name_re, valid.name)
    assert not re.fullmatch(image_parser_entry_point.mainfile_name_re, 'sample.zip')
    assert not re.fullmatch(
        image_parser_entry_point.mainfile_name_re, 'synthesis.json'
    )

    parser = SimpleNamespace(
        _mainfile_name_re=re.compile(image_parser_entry_point.mainfile_name_re),
        eln_m_def='nomad_combinatorial_thin_film.plugin.image_plugin.ImageDataset',
    )
    assert ArchiveAwareElnMatchingParser.is_mainfile(
        parser, str(valid), None, b'', '', None
    )
    assert not ArchiveAwareElnMatchingParser.is_mainfile(
        parser, f'__nomad_extracted__/{valid.name}', None, b'', '', None
    )

    loaded_parser = image_parser_entry_point.load()
    assert loaded_parser.is_mainfile(
        str(valid), 'application/zip', b'', '', None
    )
    registry_parser, _ = match_parser(str(valid))
    assert registry_parser is not None
    assert registry_parser.eln_m_def.endswith('.ImageDataset')

    existing_names = []
    context = SimpleNamespace(
        raw_path=lambda: str(tmp_path),
        get_reference=lambda name: f'reference:{name}',
        raw_path_exists=lambda name: existing_names.append(name) or True,
    )
    archive = SimpleNamespace(
        m_context=context,
        metadata=SimpleNamespace(),
        m_update_from_dict=lambda values: setattr(archive, 'data_dict', values),
    )
    loaded_parser.parse(str(valid), archive)
    loaded_parser.parse(str(valid), archive)
    assert len(existing_names) == REPROCESS_COUNT
    assert existing_names[0] == existing_names[1]
    assert archive.data_dict['data']['eln'] == (
        f'reference:{existing_names[0]}#/data'
    )


def test_extraction_supports_nested_rgb_and_separates_same_stem_archives(tmp_path):
    raw_root = tmp_path / 'raw'
    raw_root.mkdir()
    rgbzip = raw_root / 'sample.rgbzip'
    zip_file = raw_root / 'sample.zip'
    _rgb_zip(rgbzip)
    _rgb_zip(zip_file, 'other')
    context = LocalUploadContext(raw_root)

    rgb_files = extract_zip_to_upload(context, 'sample.rgbzip')
    zip_files = extract_zip_to_upload(context, 'sample.zip')

    assert any(
        path.name.endswith('metadata.json') and path.parent.name == 'rgb'
        for path in rgb_files
    )
    assert any(
        path.name.endswith('metadata.json') and path.parent.name == 'other'
        for path in zip_files
    )
    assert rgb_files[0].parents[1] != zip_files[0].parents[1]
    assert any('__nomad_extracted__' in value for value in context.processed)


def test_reload_parses_nested_metadata_png_and_registers_visualization(tmp_path):
    raw_root = tmp_path / 'raw'
    raw_root.mkdir()
    _rgb_zip(
        raw_root / 'coating.rgbzip',
        metadata_name='EXP_RGB_TEST1_rgb_metadata.json',
    )
    context = LocalUploadContext(raw_root)
    archive = SimpleNamespace(m_context=context)

    dataset = ImageDataset()
    dataset.data_file = 'coating.rgbzip'
    dataset.reload_from_source(archive, logging.getLogger('rgb-test'))

    assert dataset.source_loaded is True
    assert len(dataset.measurements) == 1
    measurement = dataset.measurements[0]
    assert measurement.metadata.timestamp == '2026-12-20T13:07:10.647676+01:00'
    assert measurement.metadata.shape == [IMAGE_HEIGHT, IMAGE_WIDTH, RGB_CHANNELS]
    assert measurement.metadata.exposure_ms.magnitude == EXPOSURE_MS
    assert measurement.metadata.is_color is True
    assert measurement.image.dimensions.width == IMAGE_WIDTH
    assert measurement.image.dimensions.height == IMAGE_HEIGHT
    assert measurement.image.dimensions.channels == RGB_CHANNELS
    assert measurement.image.visualization.image_file.endswith('/rgb/camera.png')
    assert measurement.image.image_preview == measurement.image.visualization.image_file
    assert len(measurement.image.figures) == 1
    assert len(dataset.figures) == 1
    preview_path = raw_root / measurement.image.visualization.image_file
    assert preview_path.is_file()
    assert context.processed == []
    for extracted_file in (raw_root / '__nomad_extracted__').rglob('*'):
        if extracted_file.is_file():
            parser, _ = match_parser(str(extracted_file))
            assert parser is None


def test_combinatorial_dashboard_includes_rgb_metadata_columns():
    quantities = {
        column.search_quantity
        for column in experiment_app.app.columns
    }
    assert any(quantity.endswith('.metadata.timestamp#' + IMAGE_SCHEMA) for quantity in quantities)
    assert any(quantity.endswith('.image.dimensions.width#' + IMAGE_SCHEMA) for quantity in quantities)


def test_eln_filenames_keep_archive_extension_to_avoid_collisions(tmp_path):
    raw_root = tmp_path / 'raw'
    raw_root.mkdir()
    archive = SimpleNamespace(m_context=SimpleNamespace(raw_path=lambda: str(raw_root)))
    parser = object.__new__(PortableElnMatchingParser)
    zip_name = parser.eln_name(str(raw_root / 'sample.zip'), archive)
    rgbzip_name = parser.eln_name(str(raw_root / 'sample.rgbzip'), archive)

    assert zip_name != rgbzip_name
