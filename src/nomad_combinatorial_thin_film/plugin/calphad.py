"""NOMAD schema for CALPHAD thermodynamic databases (Thermo-Calc TDB)."""

import numpy as np
import plotly.graph_objects as go
from nomad.datamodel.data import ArchiveSection, EntryData
from nomad.datamodel.metainfo.annotations import ELNAnnotation, SectionProperties
from nomad.datamodel.metainfo.plot import PlotlyFigure, PlotSection
from nomad.metainfo import Package, Quantity, Section, SubSection

from nomad_combinatorial_thin_film.categories import Uppsala

m_package = Package(
    name='CALPHAD thermodynamic database',
    description='Parsed thermodynamic database metadata and CALPHAD phase definitions.',
    categories=[Uppsala],
)


class CalphadPhase(ArchiveSection):
    """A phase definition from a TDB database."""

    m_def = Section()

    name = Quantity(type=str, description='Phase name in the TDB file.')
    sublattices = Quantity(type=int, description='Number of sublattices.')
    sublattice_site_ratios = Quantity(
        type=np.float64,
        shape=['*'],
        description='Site ratios for the phase sublattices.',
    )
    constituents = Quantity(
        type=str,
        shape=['*'],
        description='Allowed constituents, one comma-separated string per sublattice.',
    )


class CalphadFunction(ArchiveSection):
    """A raw TDB FUNCT definition; its expression is deliberately not evaluated."""

    m_def = Section()

    name = Quantity(type=str)
    start_temperature = Quantity(type=np.float64, unit='K')
    expression = Quantity(type=str, description='Original piecewise TDB expression.')
    raw_statement = Quantity(type=str)


class CalphadParameter(ArchiveSection):
    """A raw TDB PARAM definition; its expression is deliberately not evaluated."""

    m_def = Section()

    parameter_type = Quantity(type=str, description='For example G, L, or TC.')
    phase_name = Quantity(type=str)
    constituents = Quantity(type=str)
    start_temperature = Quantity(type=np.float64, unit='K')
    expression = Quantity(
        type=str, description='Original piecewise parameter expression.'
    )
    raw_statement = Quantity(type=str)


class CalphadReference(ArchiveSection):
    """A bibliographic reference declared in LIST_OF_REFERENCES."""

    m_def = Section()

    key = Quantity(type=str)
    description = Quantity(type=str)


class CalphadDatabase(EntryData, PlotSection):
    """Parsed TDB database with searchable phase and thermodynamic metadata."""

    m_def = Section(
        categories=[Uppsala],
        label='CALPHAD Database',
        a_eln=ELNAnnotation(
            properties=SectionProperties(
                order=[
                    'database_name',
                    'description',
                    'elements',
                    'phases',
                    'functions',
                    'parameters',
                    'references',
                    'raw_tdb',
                ]
            )
        ),
    )

    database_name = Quantity(type=str, description='Original TDB filename.')
    description = Quantity(
        type=str, description='Database description from the TDB header.'
    )
    elements = Quantity(
        type=str, shape=['*'], description='Elements defined in the TDB.'
    )
    raw_tdb = Quantity(type=str, description='Complete original TDB file content.')

    phases = SubSection(section_def=CalphadPhase, repeats=True)
    functions = SubSection(section_def=CalphadFunction, repeats=True)
    parameters = SubSection(section_def=CalphadParameter, repeats=True)
    references = SubSection(section_def=CalphadReference, repeats=True)

    def normalize(self, archive, logger):
        super().normalize(archive, logger)
        self.figures = []

        # A compact overview makes the amount of parsed content visible without
        # needing to open each repeated subsection in the archive.
        inventory = {
            'Elements': len(self.elements or []),
            'Phases': len(self.phases or []),
            'Functions': len(self.functions or []),
            'Parameters': len(self.parameters or []),
            #'References': len(self.references or []),
        }
        if any(inventory.values()):
            fig = go.Figure(
                go.Pie(
                    labels=list(inventory),
                    values=list(inventory.values()),
                    hole=0.45,
                    textinfo='label+value',
                    name='Definitions',
                )
            )
            fig.update_layout(
                title='Database contents',
                template='plotly_white',
            )
            self.figures.append(
                PlotlyFigure(label='Database contents', figure=fig.to_plotly_json())
            )

        if self.elements:
            phase_presence = {element: 0 for element in self.elements}
            for phase in self.phases or []:
                phase_elements = {
                    constituent.strip()
                    for sublattice in (phase.constituents or [])
                    for constituent in sublattice.split(',')
                }
                for element in phase_presence:
                    if element in phase_elements:
                        phase_presence[element] += 1

            elements = list(phase_presence)
            fig = go.Figure(
                go.Scatter(
                    x=elements,
                    y=[phase_presence[element] for element in elements],
                    mode='markers+text',
                    text=elements,
                    textposition='top center',
                    marker={
                        'size': 16,
                        'color': [phase_presence[element] for element in elements],
                        'colorscale': 'Viridis',
                        'showscale': True,
                        'colorbar': {'title': 'Phases'},
                        'line': {'width': 1, 'color': 'white'},
                    },
                    hovertemplate=(
                        '<b>%{x}</b><br>Phases containing element: %{y}<extra></extra>'
                    ),
                    name='Elements',
                )
            )
            fig.update_layout(
                title='Elements across phases',
                xaxis_title='Element',
                yaxis_title='Number of phases containing element',
                template='plotly_white',
                showlegend=False,
            )
            self.figures.append(
                PlotlyFigure(label='Elements', figure=fig.to_plotly_json())
            )

        if self.phases:
            phases = [phase for phase in self.phases if phase.sublattices is not None]
            if phases:
                phase_names = [
                    phase.name or f'Phase {index + 1}'
                    for index, phase in enumerate(phases)
                ]
                constituent_counts = [
                    len(
                        {
                            species.strip()
                            for sublattice in (phase.constituents or [])
                            for species in sublattice.split(',')
                            if species.strip()
                        }
                    )
                    for phase in phases
                ]
                fig = go.Figure(
                    go.Scatter(
                        x=phase_names,
                        y=[phase.sublattices for phase in phases],
                        mode='markers',
                        marker={
                            'size': [10 + 2 * count for count in constituent_counts],
                            'color': constituent_counts,
                            'colorscale': 'Plasma',
                            'showscale': True,
                            'colorbar': {'title': 'Allowed species'},
                        },
                        text=[', '.join(phase.constituents or []) for phase in phases],
                        customdata=constituent_counts,
                        hovertemplate=(
                            '<b>%{x}</b><br>Sublattices: %{y}'
                            '<br>Allowed species: %{customdata}'
                            '<br>Constituents: %{text}<extra></extra>'
                        ),
                        name='Phases',
                    )
                )
                fig.update_layout(
                    title='All phases',
                    xaxis_title='Phase',
                    yaxis_title='Number of sublattices',
                    template='plotly_white',
                    showlegend=False,
                )
                fig.update_xaxes(tickangle=-45)
                self.figures.append(
                    PlotlyFigure(label='All phases', figure=fig.to_plotly_json())
                )

        # if self.parameters:
        #    parameter_types = {}
        #    for parameter in self.parameters:
        #        parameter_type = parameter.parameter_type or 'Unspecified'
        #        parameter_types[parameter_type] = parameter_types.get(parameter_type, 0) + 1
        #    if parameter_types:
        #        types = sorted(parameter_types)
        #        fig = go.Figure(
        #            go.Pie(
        #                labels=types,
        #                values=[parameter_types[parameter_type] for parameter_type in types],
        #                hole=0.4,
        #                textinfo='label+value',
        #                name='Parameters',
        #            )
        #        )
        #        fig.update_layout(
        #            title='Parameters by type',
        #            template='plotly_white',
        #        )
        #        self.figures.append(
        #            PlotlyFigure(label='Parameter types', figure=fig.to_plotly_json())
        #        )


m_package.__init_metainfo__()
