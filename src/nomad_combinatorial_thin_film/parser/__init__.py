
from nomad.config.models.plugins import ElnParserEntryPoint, ParserEntryPoint


class PortableElnParserEntryPoint(ElnParserEntryPoint):
    """ELN parser entry point that normalizes source paths on Windows."""

    def load(self):
        from nomad_combinatorial_thin_film.parser.eln_parser import (
            ArchiveAwareElnMatchingParser,
        )

        return ArchiveAwareElnMatchingParser(**self.model_dump())



image_parser_entry_point = PortableElnParserEntryPoint(
    name='ImageParser',
    description='Parser for RGB image datasets in .rgbzip archives.',
    mainfile_name_re=r'(?i).*\.rgbzip$',
    eln_m_def=(
        'nomad_combinatorial_thin_film.plugin.image_plugin.ImageDataset'
    ),
    data_type='RGB image dataset',
)



hyperspectral_parser_entry_point = PortableElnParserEntryPoint(
    name='HyperspectralParser',
    description=(
        'Parser for hyperspectral ENVI datasets with .hdr/.bil files or '
        '.zip/.hyperzip archives.'
    ),
    mainfile_name_re=r'(?i).*(?:\.hdr|\.(?:zip|hyperzip))$',
    eln_m_def=(
        'nomad_combinatorial_thin_film.plugin.hyperspectral_plugin.HyperspectralDataset'
    ),
    data_type='Hyperspectral ENVI dataset',
)


#parser_entry_point = image_parser_entry_point


class ExperimentPlanParserEntryPoint(ParserEntryPoint):
    """Entry point for the live experiment YAML parser."""

    def load(self):
        from nomad_combinatorial_thin_film.parser.experiment_plan_parser import (
            ExperimentPlanParser,
        )

        return ExperimentPlanParser(**self.dict())




experiment_plan_parser_entry_point = ExperimentPlanParserEntryPoint(
    name='ExperimentWorkflowParser',
    description='Parser for live combinatorial experiment progress YAML files.',
    mainfile_name_re=r'(?i).*progress.*\.ya?ml$',
)



sulfurization_parser_entry_point = PortableElnParserEntryPoint(
    name='SulfurizationParser',
    description=(
        'Parser for PicoLog PLW sulfurization temperature measurements, '
        'including .zip, .sulferzip, .sulfurzip, and .sulfurizationzip archives.'
    ),
    mainfile_name_re=r'(?i).*\.plw$',
    eln_m_def=('nomad_combinatorial_thin_film.plugin.sulfurization.SulfurizationRun'),
    data_type='Sulfurization measurement',
)


class XRDParserEntryPoint(ParserEntryPoint):
    def load(self):
        from nomad_combinatorial_thin_film.parser.xrd_parser import XRDParser

        return XRDParser(**self.dict())


xrd_parser_entry_point = XRDParserEntryPoint(
    name='XRDParser',
    description=(
        'Parser for spatially resolved XRD measurements '
        'from ZIP archives containing ASC or XRDML files. Use .xrdzip when '
        'uploading through a service that automatically extracts .zip files.'
    ),
    mainfile_name_re=r'(?i)^.*\.(?:zip|xrdzip)$',
)


class RTPParserEntryPoint(ParserEntryPoint):
    def load(self):
        from nomad_combinatorial_thin_film.parser.rtp_parser import RTPParser

        return RTPParser(**self.dict())


rtp_parser_entry_point = RTPParserEntryPoint(
    name='RTPParser',
    description=(
        'Parser for rapid thermal processing JSON files '
        'containing process metadata and time-series measurements.'
    ),
    mainfile_name_re=r'.*\.json$',
    mainfile_contents_re=r'"run_id"\s*:',
)


class TDBParserEntryPoint(ParserEntryPoint):
    def load(self):
        from nomad_combinatorial_thin_film.parser.tdb_parser import TDBParser

        return TDBParser(**self.dict())


tdb_parser_entry_point = TDBParserEntryPoint(
    name='TDBParser',
    description=(
        'Parser for Thermo-Calc Database (TDB) files '
        'containing thermodynamic data and phase information.'
    ),
    mainfile_name_re=r'.*\.tdb$',
)
