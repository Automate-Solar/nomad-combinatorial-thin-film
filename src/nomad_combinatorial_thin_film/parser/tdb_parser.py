"""Parser for Thermo-Calc TDB files used by the CALPHAD schema."""

import re
from pathlib import Path

from nomad.parsing.parser import MatchingParser

from nomad_combinatorial_thin_film.plugin.calphad import (
    CalphadDatabase,
    CalphadFunction,
    CalphadParameter,
    CalphadPhase,
    CalphadReference,
)


def _tdb_statements(text: str) -> list[str]:
    """Collect semicolon/! terminated TDB statements across line breaks.

    TDB comments beginning with '$' are removed. Exclamation marks inside
    quoted strings are retained.
    """
    statements = []
    buffer = []
    quote = None
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith('$'):
            continue
        buffer.append(line)
        joined = ' '.join(buffer)
        for char in line:
            if quote:
                if char == quote:
                    quote = None
            elif char in ('"', "'"):
                quote = char
        if '!' in joined and quote is None:
            # A TDB statement terminates at '!'; retain any trailing material
            # as a separate buffer in case a file places statements together.
            parts = joined.split('!')
            for part in parts[:-1]:
                if part.strip():
                    statements.append(part.strip())
            buffer = [parts[-1]] if parts[-1].strip() else []
    if buffer and ''.join(buffer).strip():
        # Incomplete final statements are preserved in raw_tdb but not parsed.
        pass
    return statements


def _parse_functions(statements: list[str], entry: CalphadDatabase) -> None:
    pattern = re.compile(r'^FUNCT\s+(\S+)\s+([-+]?\d+(?:\.\d+)?)\s+(.*)$', re.I)
    for statement in statements:
        match = pattern.match(statement)
        if not match:
            continue
        section = CalphadFunction()
        section.name = match.group(1)
        section.start_temperature = float(match.group(2))
        section.expression = match.group(3).strip()
        section.raw_statement = statement + ' !'
        entry.functions.append(section)


def _parse_parameters(statements: list[str], entry: CalphadDatabase) -> None:
    pattern = re.compile(r'^PARAM\s+(\w+)\s*\((.*?)\)\s*(.*)$', re.I)
    temperature_pattern = re.compile(r'^\s*([-+]?\d+(?:\.\d+)?)\s+(.*)$', re.S)
    for statement in statements:
        match = pattern.match(statement)
        if not match:
            continue
        body_match = temperature_pattern.match(match.group(3))
        section = CalphadParameter()
        section.parameter_type = match.group(1).upper()
        phase_and_constituents = match.group(2).strip()
        if ',' in phase_and_constituents:
            section.phase_name, section.constituents = (
                item.strip() for item in phase_and_constituents.split(',', 1)
            )
        else:
            section.phase_name = phase_and_constituents
            section.constituents = ''
        if body_match:
            section.start_temperature = float(body_match.group(1))
            section.expression = body_match.group(2).strip()
        else:
            section.expression = match.group(3).strip()
        section.raw_statement = statement + ' !'
        entry.parameters.append(section)


def _parse_references(text: str, entry: CalphadDatabase) -> None:
    """Read reference descriptions, including quoted strings spanning lines."""
    match = re.search(
        r'LIST_OF_REFERENCES(.*?)(?:^\s*!\s*$)',
        text,
        flags=re.IGNORECASE | re.MULTILINE | re.DOTALL,
    )
    if not match:
        return
    reference_text = match.group(1)
    pattern = re.compile(r"(\S+)\s+['\"](.*?)['\"]", re.DOTALL)
    for reference_match in pattern.finditer(reference_text):
        reference = CalphadReference()
        reference.key = reference_match.group(1)
        reference.description = ' '.join(reference_match.group(2).split())
        entry.references.append(reference)


class TDBParser(MatchingParser):
    """NOMAD parser for Thermo-Calc TDB files.

    pycalphad supplies the authoritative parsed element/phase model. The raw
    file and original FUNCT/PARAM expressions are also retained in NOMAD so
    that no thermodynamic expression is silently discarded or evaluated.
    """

    def parse(self, mainfile, archive, logger=None, child_archives=None) -> None:
        if archive.data is not None:
            if logger:
                logger.debug('Archive already has data; skipping TDB parsing.')
            return

        from pycalphad import Database

        path = Path(mainfile)
        raw_text = path.read_text(encoding='utf-8', errors='replace')
        database = Database(str(path))

        entry = CalphadDatabase()
        entry.database_name = path.name
        entry.raw_tdb = raw_text
        entry.description = next(
            (
                line.lstrip('$ ').strip()
                for line in raw_text.splitlines()
                if line.strip().startswith('$') and len(line.strip()) > 1
            ),
            'Thermo-Calc TDB database',
        )

        # Keep chemically meaningful elements; VA and electron gas are
        # bookkeeping species rather than elements for the search interface.
        entry.elements = sorted(
            str(element)
            for element in database.elements
            if str(element) not in {'VA', '/-'}
        )

        for phase_name, phase_model in database.phases.items():
            phase = CalphadPhase()
            phase.name = str(phase_name)
            phase.sublattices = len(phase_model.sublattices)
            phase.sublattice_site_ratios = [
                float(value) for value in phase_model.sublattices
            ]
            phase.constituents = [
                ', '.join(sorted(str(species) for species in sublattice))
                for sublattice in phase_model.constituents
            ]
            entry.phases.append(phase)

        statements = _tdb_statements(raw_text)
        _parse_functions(statements, entry)
        _parse_parameters(statements, entry)
        _parse_references(raw_text, entry)

        archive.data = entry
        if logger:
            logger.info(
                'Parsed TDB database %s: %d elements, %d phases, %d parameters.',
                path.name,
                len(entry.elements or []),
                len(entry.phases or []),
                len(entry.parameters or []),
            )
