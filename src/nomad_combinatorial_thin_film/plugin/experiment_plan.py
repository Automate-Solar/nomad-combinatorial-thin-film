
"""NOMAD schema for live combinatorial thin-film experiment workflows."""

import plotly.graph_objects as go

from nomad.datamodel.data import ArchiveSection, EntryData
from nomad.datamodel.metainfo.annotations import ELNAnnotation, SectionProperties
from nomad.datamodel.metainfo.plot import PlotlyFigure, PlotSection
from nomad.metainfo import Package, Quantity, Section, SubSection

from nomad_combinatorial_thin_film.categories import Uppsala


m_package = Package(
    name='Uppsala Experiment Workflow',
    description=(
        'Generic experiment metadata, materials composition, synthesis '
        'parameters, characterization, and live execution progress.'
    ),
    categories=[Uppsala],
)


class ElementFraction(ArchiveSection):
    """One element and its fractional composition."""

    m_def = Section(
        label='Element fraction',
        a_eln=ELNAnnotation(
            properties=SectionProperties(order=['element', 'fraction'])
        ),
    )

    element = Quantity(
        type=str,
        description='Chemical element symbol, for example Cu, Zn, Sn, or S.',
        a_eln=ELNAnnotation(component='StringEditQuantity'),
    )

    fraction = Quantity(
        type=float,
        description='Element fraction, normally between 0 and 1.',
        a_eln=ELNAnnotation(component='NumberEditQuantity'),
    )


class SampleMetadata(ArchiveSection):
    """Metadata describing the sample used in the experiment."""

    m_def = Section(
        label='Sample metadata',
        a_eln=ELNAnnotation(
            properties=SectionProperties(
                order=[
                    'sample_name',
                    'substrate_material',
                    'substrate_geometry',
                    'substrate_diameter_mm',
                    'sample_position',
                    'sample_description',
                    'operator_notes',
                ]
            )
        ),
    )

    sample_name = Quantity(
        type=str,
        a_eln=ELNAnnotation(component='StringEditQuantity'),
    )

    substrate_material = Quantity(
        type=str,
        a_eln=ELNAnnotation(component='StringEditQuantity'),
    )

    substrate_geometry = Quantity(
        type=str,
        a_eln=ELNAnnotation(component='StringEditQuantity'),
    )

    substrate_diameter_mm = Quantity(
        type=float,
        unit='mm',
        a_eln=ELNAnnotation(component='NumberEditQuantity'),
    )

    sample_position = Quantity(
        type=str,
        a_eln=ELNAnnotation(component='StringEditQuantity'),
    )

    sample_description = Quantity(
        type=str,
        a_eln=ELNAnnotation(component='StringEditQuantity'),
    )

    operator_notes = Quantity(
        type=str,
        a_eln=ELNAnnotation(component='StringEditQuantity'),
    )


class CharacterizationTechnique(ArchiveSection):
    """One characterization technique and its configuration."""

    m_def = Section(
        label='Characterization technique',
        a_eln=ELNAnnotation(
            properties=SectionProperties(
                order=[
                    'technique',
                    'enabled',
                    'mode',
                    'condition',
                    'processing',
                    'configuration_json',
                ]
            )
        ),
    )

    technique = Quantity(
        type=str,
        description='Characterization technique identifier.',
        a_eln=ELNAnnotation(component='StringEditQuantity'),
    )

    enabled = Quantity(
        type=bool,
        a_eln=ELNAnnotation(component='BoolEditQuantity'),
    )

    mode = Quantity(
        type=str,
        a_eln=ELNAnnotation(component='StringEditQuantity'),
    )

    condition = Quantity(
        type=str,
        a_eln=ELNAnnotation(component='StringEditQuantity'),
    )

    processing = Quantity(
        type=str,
        a_eln=ELNAnnotation(component='StringEditQuantity'),
    )

    configuration_json = Quantity(
        type=str,
        description='Complete characterization configuration as JSON.',
        a_eln=ELNAnnotation(component='StringEditQuantity'),
    )


class WorkflowStep(ArchiveSection):
    """One orchestrator-managed experiment step."""

    m_def = Section(
        label='Workflow step',
        a_eln=ELNAnnotation(
            properties=SectionProperties(
                order=[
                    'step_id',
                    'name',
                    'started',
                    'stopped',
                    'done',
                    'entry_id',
                    'entry_url',
                ]
            )
        ),
    )

    step_id = Quantity(
        type=str,
        description='Stable step identifier supplied by the orchestrator.',
        a_eln=ELNAnnotation(component='StringEditQuantity'),
    )

    name = Quantity(
        type=str,
        description='Human-readable workflow step name.',
        a_eln=ELNAnnotation(component='StringEditQuantity'),
    )

    started = Quantity(
        type=bool,
        description='Whether execution of this step has started.',
        a_eln=ELNAnnotation(component='BoolEditQuantity'),
    )

    stopped = Quantity(
        type=bool,
        description='Whether execution of this step was stopped.',
        a_eln=ELNAnnotation(component='BoolEditQuantity'),
    )

    done = Quantity(
        type=bool,
        description='Whether this step has completed successfully.',
        a_eln=ELNAnnotation(component='BoolEditQuantity'),
    )

    entry_id = Quantity(
        type=str,
        description='NOMAD entry identifier, if an entry is available.',
        a_eln=ELNAnnotation(component='StringEditQuantity'),
    )

    entry_url = Quantity(
        type=str,
        description='NOMAD entry URL, if an entry is available.',
        a_eln=ELNAnnotation(component='StringEditQuantity'),
    )

    @property
    def execution_status(self):
        """Return a normalized status derived from the orchestrator flags."""
        if self.done:
            return 'completed'
        if self.stopped:
            return 'stopped'
        if self.started:
            return 'running'
        return 'not_started'


class ExperimentProgress(ArchiveSection):
    """Overall execution state and ordered workflow steps."""

    m_def = Section(
        label='Experiment progress',
        a_eln=ELNAnnotation(
            properties=SectionProperties(
                order=['started', 'stopped', 'done', 'steps']
            )
        ),
    )

    started = Quantity(
        type=bool,
        a_eln=ELNAnnotation(component='BoolEditQuantity'),
    )

    stopped = Quantity(
        type=bool,
        a_eln=ELNAnnotation(component='BoolEditQuantity'),
    )

    done = Quantity(
        type=bool,
        a_eln=ELNAnnotation(component='BoolEditQuantity'),
    )

    steps = SubSection(
        section_def=WorkflowStep,
        repeats=True,
    )


class ExperimentWorkflow(EntryData, PlotSection):
    """Generic experiment record with live workflow visualization."""

    m_def = Section(
        categories=[Uppsala],
        label='Experiment Workflow',
        a_eln=ELNAnnotation(
            properties=SectionProperties(
                order=[
                    'schema_version',
                    'campaign_id',
                    'campaign_name',
                    'experiment_id',
                    'experiment_name',
                    'generated_at',
                    'sample_id',
                    'sample_metadata',
                    'elements',
                    'stoichiometry',
                    'deposition_composition',
                    'deposition_json',
                    'post_processing_json',
                    'characterization',
                    'campaign_definition',
                    'progress',
                ]
            )
        ),
    )

    schema_version = Quantity(
        type=str,
        description='Version of the experiment YAML schema.',
        a_eln=ELNAnnotation(component='StringEditQuantity'),
    )

    campaign_id = Quantity(
        type=str,
        a_eln=ELNAnnotation(component='StringEditQuantity'),
    )

    campaign_name = Quantity(
        type=str,
        a_eln=ELNAnnotation(component='StringEditQuantity'),
    )

    experiment_id = Quantity(
        type=str,
        a_eln=ELNAnnotation(component='StringEditQuantity'),
    )

    experiment_name = Quantity(
        type=str,
        a_eln=ELNAnnotation(component='StringEditQuantity'),
    )

    generated_at = Quantity(
        type=str,
        description='Timestamp supplied by the experiment orchestrator.',
        a_eln=ELNAnnotation(component='StringEditQuantity'),
    )

    sample_id = Quantity(
        type=str,
        a_eln=ELNAnnotation(component='StringEditQuantity'),
    )

    sample_metadata = SubSection(
        section_def=SampleMetadata,
    )

    elements = Quantity(
        type=str,
        shape=['*'],
        description='List of chemical elements in the experiment.',
        a_eln=ELNAnnotation(component='StringEditQuantity'),
    )

    stoichiometry = SubSection(
        section_def=ElementFraction,
        repeats=True,
    )

    deposition_composition = SubSection(
        section_def=ElementFraction,
        repeats=True,
    )

    deposition_json = Quantity(
        type=str,
        description=(
            'Complete synthesis.deposition configuration serialized as JSON. '
            'Retains all setpoints and fields, including fields not explicitly '
            'modeled by this schema.'
        ),
        a_eln=ELNAnnotation(component='StringEditQuantity'),
    )

    post_processing_json = Quantity(
        type=str,
        description=(
            'Complete synthesis.post_processing configuration serialized as JSON.'
        ),
        a_eln=ELNAnnotation(component='StringEditQuantity'),
    )

    characterization = SubSection(
        section_def=CharacterizationTechnique,
        repeats=True,
    )

    campaign_definition = Quantity(
        type=str,
        description='Source campaign-definition path.',
        a_eln=ELNAnnotation(component='StringEditQuantity'),
    )

    progress = SubSection(
        section_def=ExperimentProgress,
    )

    def plot(self):
        """Create composition and live workflow plots."""
        figures = []

        # --------------------------------------------------------------
        # Composition plot
        # --------------------------------------------------------------
        composition = self.stoichiometry or []

        valid_composition = [
            item
            for item in composition
            if item.element is not None and item.fraction is not None
        ]

        if valid_composition:
            composition_figure = go.Figure(
                data=[
                    go.Pie(
                        labels=[item.element for item in valid_composition],
                        values=[item.fraction for item in valid_composition],
                        textinfo='label+percent',
                        hovertemplate=(
                            '%{label}<br>Fraction: %{value:.5f}'
                            '<br>Percentage: %{percent}<extra></extra>'
                        ),
                    )
                ]
            )

            composition_figure.update_layout(
                title='Nominal material composition',
                template='plotly_white',
                showlegend=True,
            )

            figures.append(
                PlotlyFigure(
                    label='Material composition',
                    figure=composition_figure.to_plotly_json(),
                )
            )

        # --------------------------------------------------------------
        # Workflow graph
        # --------------------------------------------------------------
        steps = self.progress.steps if self.progress is not None else []

        if steps:
            status_colors = {
                'completed': '#2ca25f',
                'running': '#3182bd',
                'not_started': '#b8bec5',
                'stopped': '#f0a202',
            }

            y_positions = list(range(len(steps) - 1, -1, -1))
            x_positions = [0] * len(steps)

            labels = [
                step.name or step.step_id or f'Step {index + 1}'
                for index, step in enumerate(steps)
            ]

            statuses = [step.execution_status for step in steps]
            colors = [status_colors[status] for status in statuses]

            hover_text = [
                (
                    f'<b>{labels[index]}</b>'
                    f'<br>ID: {step.step_id or "Not specified"}'
                    f'<br>Status: {statuses[index].replace("_", " ").title()}'
                    f'<br>Started: {step.started}'
                    f'<br>Stopped: {step.stopped}'
                    f'<br>Done: {step.done}'
                )
                for index, step in enumerate(steps)
            ]

            workflow_figure = go.Figure()

            # Connect consecutive steps.
            for index in range(len(steps) - 1):
                workflow_figure.add_annotation(
                    x=0,
                    y=y_positions[index + 1] + 0.35,
                    ax=0,
                    ay=y_positions[index] - 0.35,
                    xref='x',
                    yref='y',
                    axref='x',
                    ayref='y',
                    text='',
                    showarrow=True,
                    arrowhead=2,
                    arrowsize=1,
                    arrowwidth=1.5,
                    arrowcolor='#9aa3ab',
                )

            workflow_figure.add_trace(
                go.Scatter(
                    x=x_positions,
                    y=y_positions,
                    mode='markers+text',
                    marker=dict(
                        size=38,
                        color=colors,
                        line=dict(color='white', width=2),
                    ),
                    text=labels,
                    textposition='middle right',
                    textfont=dict(size=12, color='#263238'),
                    hovertext=hover_text,
                    hoverinfo='text',
                    showlegend=False,
                )
            )

            workflow_figure.update_layout(
                title='Experiment execution workflow',
                template='plotly_white',
                showlegend=False,
                height=max(350, 110 * len(steps)),
                margin=dict(l=30, r=180, t=60, b=30),
                xaxis=dict(
                    visible=False,
                    range=[-0.5, 3.0],
                    fixedrange=True,
                ),
                yaxis=dict(
                    visible=False,
                    range=[-0.7, len(steps) - 0.3],
                    fixedrange=True,
                ),
            )

            figures.append(
                PlotlyFigure(
                    label='Live experiment workflow',
                    figure=workflow_figure.to_plotly_json(),
                )
            )

        self.figures = figures


m_package.__init_metainfo__()
