from nomad.config.models.plugins import ParserEntryPoint


class RGBImageParserEntryPoint(ParserEntryPoint):

    def load(self):
        from nomad_combinatorial_thin_film.parser.image_parser import (
            RGBImageParser,
        )

        return RGBImageParser(**self.dict())


image_parser_entry_point = RGBImageParserEntryPoint(
    name='ImageParser',
    description='Parser for RGB image datasets in .rgbzip directories.',
    mainfile_name_re=r'(?i).*\.rgbzip[/\\][^/\\]+_rgb_metadata\.json$',
)


class HyperspectralParserEntryPoint(ParserEntryPoint):
    def load(self):
        from nomad_combinatorial_thin_film.parser.hyperspectral_parser import (
            HyperspectralRootParser,
        )

        return HyperspectralRootParser(**self.dict())


hyperspectral_parser_entry_point = HyperspectralParserEntryPoint(
    name='HyperspectralParser',
    description='Parser for hyperspectral ENVI datasets with .hdr/.bil cube files.',
    mainfile_name_re=r'.*(\.hdr)$',
)


parser_entry_point = image_parser_entry_point
