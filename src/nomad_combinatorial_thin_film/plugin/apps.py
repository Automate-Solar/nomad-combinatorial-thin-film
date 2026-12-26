
"""NOMAD search app for the Uppsala combinatorial thin-film workflow."""

from nomad.config.models.plugins import AppEntryPoint
from nomad.config.models.ui import (
    App,
    Axis,
    Column,
    Menu,
    MenuItemHistogram,
    MenuItemTerms,
    MenuSizeEnum,
    SearchQuantities,
)

# ---------------------------------------------------------------------
# Schema references
# ---------------------------------------------------------------------

EXPERIMENT_WORKFLOW_SCHEMA = (
    'nomad_combinatorial_thin_film.plugin.experiment_plan.ExperimentWorkflow'
)

IMAGE_SCHEMA = (
    'nomad_combinatorial_thin_film.plugin.image_plugin.ImageDataset'
)

SCHEMAS = [
    EXPERIMENT_WORKFLOW_SCHEMA,
    'nomad_combinatorial_thin_film.plugin.sputter.UppsalaSputtering',
    'nomad_combinatorial_thin_film.plugin.xrd.XRDRun',
    'nomad_combinatorial_thin_film.plugin.xrd_plugin.DTUXRDMeasurement',
    'nomad_combinatorial_thin_film.plugin.rtp.RTPRun',
    'nomad_combinatorial_thin_film.plugin.sulfurization.SulfurizationRun',
    'nomad_combinatorial_thin_film.plugin.hyperspectral_plugin.HyperspectralDataset',
    IMAGE_SCHEMA,
]


# ---------------------------------------------------------------------
# Dashboard layout
# ---------------------------------------------------------------------

CREATION_DATE_WIDGET = {
    'type': 'histogram',
    'title': 'Experiment and measurement records over time',
    'show_input': False,
    'autorange': True,
    'nbins': 30,
    'x': {
        'search_quantity': 'entry_create_time',
        'title': 'Record creation date',
    },
    'y': {
        'scale': 'linear',
    },
    'layout': {
        'xxl': {
            'minH': 3,
            'minW': 6,
            'h': 5,
            'w': 36,
            'x': 0,
            'y': 0,
        },
        'xl': {
            'minH': 3,
            'minW': 6,
            'h': 4,
            'w': 30,
            'x': 0,
            'y': 0,
        },
        'lg': {
            'minH': 3,
            'minW': 6,
            'h': 4,
            'w': 24,
            'x': 0,
            'y': 0,
        },
        'md': {
            'minH': 3,
            'minW': 6,
            'h': 4,
            'w': 18,
            'x': 0,
            'y': 0,
        },
        'sm': {
            'minH': 3,
            'minW': 6,
            'h': 4,
            'w': 6,
            'x': 0,
            'y': 0,
        },
    },
}


# ---------------------------------------------------------------------
# Main experiment app
# ---------------------------------------------------------------------

experiment_app = AppEntryPoint(
    name='Combinatorial Experiments App',
    description=(
        'Central search and overview app for Uppsala '
        'combinatorial thin-film experiments and measurements.'
    ),
    app=App(
        label='Combinatorial Experiments',
        path='combinatorial-experiments',
        category='Experiments',
        description="""
        Central overview of the Uppsala combinatorial thin-film
        research workflow.

        Search live experiment workflows, sputtering records, XRD
        measurements, RTP processes, sulfurization measurements,
        hyperspectral datasets, and image datasets from one interface.
        """,
        # Search across all registered workflow schemas.
        search_quantities=SearchQuantities(
            include=[f'*#{schema}' for schema in SCHEMAS],
        ),
        # Common columns and image-specific metadata.
        columns=[
            Column(
                search_quantity=(
                    f'data.measurements[*].metadata.timestamp#{IMAGE_SCHEMA}'
                ),
                selected=True,
                label='Image acquisition time',
            ),
            Column(
                search_quantity=(
                    f'data.measurements[*].metadata.exposure_ms#{IMAGE_SCHEMA}'
                ),
                selected=True,
                label='Image exposure (ms)',
            ),
            Column(
                search_quantity=(
                    f'data.measurements[*].metadata.gain#{IMAGE_SCHEMA}'
                ),
                selected=True,
                label='Image gain',
            ),
            Column(
                search_quantity=(
                    f'data.measurements[*].image.dimensions.width#{IMAGE_SCHEMA}'
                ),
                selected=True,
                label='Image width',
            ),
            Column(
                search_quantity=(
                    f'data.measurements[*].image.dimensions.height#{IMAGE_SCHEMA}'
                ),
                selected=True,
                label='Image height',
            ),
            Column(
                search_quantity='entry_name',
                selected=True,
                label='Record name',
            ),
            Column(
                search_quantity='entry_type',
                selected=True,
                label='Record type',
            ),
            Column(
                search_quantity='entry_create_time',
                selected=True,
                label='Creation date',
            ),
            Column(
                search_quantity='main_author.name',
                selected=True,
                label='Main author',
            ),
        ],
        # Search and filtering menu.
        menu=Menu(
            title='Experiment filters',
            size=MenuSizeEnum.XL,
            items=[
                MenuItemTerms(
                    title='Record type',
                    search_quantity='entry_type',
                    show_input=True,
                ),
                MenuItemTerms(
                    title='Authors',
                    search_quantity='authors.name',
                    show_input=True,
                ),
                MenuItemHistogram(
                    title='Creation date',
                    x=Axis(
                        search_quantity='entry_create_time',
                    ),
                ),
            ],
        ),
        # Do not lock to one entry_type because this app searches
        # several different schema types.
        dashboard={
            'widgets': [
                CREATION_DATE_WIDGET,
            ],
        },
    ),
)
