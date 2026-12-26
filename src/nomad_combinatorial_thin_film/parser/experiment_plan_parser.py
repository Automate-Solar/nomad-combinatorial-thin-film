
"""Parser for schema-versioned combinatorial experiment YAML files."""

import json
import logging
from pathlib import Path
from typing import Any

import yaml
from nomad.parsing.parser import MatchingParser

from nomad_combinatorial_thin_film.plugin.experiment_plan import (
    CharacterizationTechnique,
    ElementFraction,
    ExperimentProgress,
    ExperimentWorkflow,
    SampleMetadata,
    WorkflowStep,
)

logger = logging.getLogger(__name__)


SUPPORTED_SCHEMA_VERSIONS = {'2.0'}


def _as_mapping(value: Any, field_name: str) -> dict:
    """Validate that a YAML value is a mapping."""
    if value is None:
        return {}

    if not isinstance(value, dict):
        raise ValueError(f"'{field_name}' must be a YAML mapping.")

    return value


def _as_list(value: Any, field_name: str) -> list:
    """Validate that a YAML value is a list."""
    if value is None:
        return []

    if not isinstance(value, list):
        raise ValueError(f"'{field_name}' must be a YAML list.")

    return value


def _as_bool(value: Any, field_name: str, default: bool = False) -> bool:
    """Validate Boolean values without accepting strings such as 'false'."""
    if value is None:
        return default

    if not isinstance(value, bool):
        raise ValueError(f"'{field_name}' must be a Boolean.")

    return value


def _as_fraction(value: Any, field_name: str) -> float:
    """Convert and validate an element fraction."""
    if isinstance(value, bool):
        raise ValueError(f"'{field_name}' must be numeric, not Boolean.")

    try:
        fraction = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"'{field_name}' must be numeric.") from exc

    if not 0.0 <= fraction <= 1.0:
        raise ValueError(
            f"'{field_name}' must be between 0 and 1; got {fraction}."
        )

    return fraction


def _json_string(value: Any) -> str:
    """Serialize a YAML-compatible object while preserving its contents."""
    return json.dumps(value, ensure_ascii=False, indent=2)


def _parse_composition(
    elements: Any,
    composition: Any,
    field_name: str,
) -> list[ElementFraction]:
    """Convert an element-to-fraction mapping into repeated NOMAD sections."""
    element_list = _as_list(elements, 'materials.elements')
    composition = _as_mapping(composition, field_name)

    if not element_list and composition:
        raise ValueError(
            f"'{field_name}' contains values but materials.elements is empty."
        )

    if len(element_list) != len(set(element_list)):
        raise ValueError('materials.elements contains duplicate elements.')

    if not all(isinstance(element, str) and element.strip() for element in element_list):
        raise ValueError('materials.elements must contain non-empty element symbols.')

    unexpected = set(composition) - set(element_list)
    if unexpected:
        raise ValueError(
            f"Unexpected elements in '{field_name}': {sorted(unexpected)}."
        )

    missing = set(element_list) - set(composition)
    if missing:
        raise ValueError(
            f"Missing elements in '{field_name}': {sorted(missing)}."
        )

    fractions = []
    total = 0.0

    # Preserve the order defined in materials.elements.
    for element in element_list:
        fraction = _as_fraction(
            composition[element],
            f'{field_name}.{element}',
        )

        item = ElementFraction()
        item.element = element
        item.fraction = fraction

        fractions.append(item)
        total += fraction

    if fractions and abs(total - 1.0) > 1e-3:
        raise ValueError(
            f"Fractions in '{field_name}' must sum to 1.0; got {total:.6f}."
        )

    return fractions


def _parse_sample_metadata(data: Any) -> SampleMetadata | None:
    """Populate sample metadata."""
    data = _as_mapping(data, 'sample_metadata')

    if not data:
        return None

    sample = SampleMetadata()

    for field in (
        'sample_name',
        'substrate_material',
        'substrate_geometry',
        'sample_position',
        'sample_description',
        'operator_notes',
    ):
        value = data.get(field)
        if value is not None:
            setattr(sample, field, str(value))

    diameter = data.get('substrate_diameter_mm')
    if diameter is not None:
        sample.substrate_diameter_mm = float(diameter)

    return sample


def _parse_characterization(data: Any) -> list[CharacterizationTechnique]:
    """Parse an arbitrary number of characterization techniques."""
    techniques = []

    for index, item in enumerate(
        _as_list(data, 'characterization')
    ):
        item = _as_mapping(item, f'characterization[{index}]')

        technique = CharacterizationTechnique()

        if item.get('technique') is not None:
            technique.technique = str(item['technique'])

        if 'enabled' in item:
            technique.enabled = _as_bool(
                item['enabled'],
                f'characterization[{index}].enabled',
            )

        for field in ('mode', 'condition', 'processing'):
            value = item.get(field)
            if value is not None:
                setattr(technique, field, str(value))

        # Preserve additional technique-specific configuration.
        extra_fields = {
            key: value
            for key, value in item.items()
            if key not in {
                'technique',
                'enabled',
                'mode',
                'condition',
                'processing',
            }
        }

        if extra_fields:
            technique.configuration_json = _json_string(extra_fields)

        techniques.append(technique)

    return techniques


def _parse_progress(data: Any) -> ExperimentProgress | None:
    """Parse overall progress and an arbitrary number of workflow steps."""
    data = _as_mapping(data, 'progress')

    if not data:
        return None

    progress = ExperimentProgress()

    for field in ('started', 'stopped', 'done'):
        setattr(
            progress,
            field,
            _as_bool(data.get(field), f'progress.{field}'),
        )

    steps = []

    for index, item in enumerate(_as_list(data.get('steps'), 'progress.steps')):
        item = _as_mapping(item, f'progress.steps[{index}]')

        step = WorkflowStep()

        for field in ('step_id', 'name', 'entry_id', 'entry_url'):
            value = item.get(field)
            if value is not None:
                setattr(step, field, str(value))

        for field in ('started', 'stopped', 'done'):
            setattr(
                step,
                field,
                _as_bool(
                    item.get(field),
                    f'progress.steps[{index}].{field}',
                ),
            )

        if not step.step_id:
            raise ValueError(
                f'progress.steps[{index}] is missing its required step_id.'
            )

        steps.append(step)

    step_ids = [step.step_id for step in steps]
    if len(step_ids) != len(set(step_ids)):
        raise ValueError('progress.steps contains duplicate step_id values.')

    progress.steps = steps
    return progress


def parse_experiment_plan_document(text: str) -> ExperimentWorkflow:
    """Parse a schema-versioned experiment YAML document into NOMAD data."""
    try:
        document = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        raise ValueError(f'Invalid experiment YAML: {exc}') from exc

    document = _as_mapping(document, 'experiment document')

    version = str(document.get('schema_version', ''))
    if version not in SUPPORTED_SCHEMA_VERSIONS:
        raise ValueError(
            f'Unsupported experiment schema version {version!r}. '
            f'Supported versions: {sorted(SUPPORTED_SCHEMA_VERSIONS)}.'
        )

    materials = _as_mapping(document.get('materials'), 'materials')
    synthesis = _as_mapping(document.get('synthesis'), 'synthesis')

    deposition = _as_mapping(
        synthesis.get('deposition'),
        'synthesis.deposition',
    )

    post_processing = _as_mapping(
        synthesis.get('post_processing'),
        'synthesis.post_processing',
    )

    deposition_setpoints = _as_mapping(
        deposition.get('setpoints'),
        'synthesis.deposition.setpoints',
    )

    # Build the main NOMAD entry.
    workflow = ExperimentWorkflow()

    # --------------------------------------------------------------
    # Experiment metadata
    # --------------------------------------------------------------
    for field in (
        'schema_version',
        'campaign_id',
        'campaign_name',
        'experiment_id',
        'experiment_name',
        'generated_at',
        'sample_id',
        'campaign_definition',
    ):
        value = document.get(field)
        if value is not None:
            setattr(workflow, field, str(value))

    # --------------------------------------------------------------
    # Sample metadata
    # --------------------------------------------------------------
    sample_metadata = _parse_sample_metadata(
        document.get('sample_metadata')
    )
    if sample_metadata is not None:
        workflow.sample_metadata = sample_metadata

    # --------------------------------------------------------------
    # Materials and composition
    # --------------------------------------------------------------
    elements = _as_list(
        materials.get('elements'),
        'materials.elements',
    )

    workflow.elements = elements

    workflow.stoichiometry = _parse_composition(
        elements,
        materials.get('stoichiometry'),
        'materials.stoichiometry',
    )

    deposition_composition = deposition_setpoints.get('composition')

    if deposition_composition is not None:
        workflow.deposition_composition = _parse_composition(
            elements,
            deposition_composition,
            'synthesis.deposition.setpoints.composition',
        )

    # Retain the complete deposition and post-processing configurations.
    if deposition:
        workflow.deposition_json = _json_string(deposition)

    if post_processing:
        workflow.post_processing_json = _json_string(post_processing)

    # --------------------------------------------------------------
    # Characterization
    # --------------------------------------------------------------
    workflow.characterization = _parse_characterization(
        document.get('characterization')
    )

    # --------------------------------------------------------------
    # Live experiment progress
    # --------------------------------------------------------------
    progress = _parse_progress(document.get('progress'))

    if progress is not None:
        workflow.progress = progress

    # --------------------------------------------------------------
    # Visualization
    # --------------------------------------------------------------
    workflow.plot()

    return workflow


class ExperimentPlanParser(MatchingParser):
    """NOMAD parser for experiment YAML mainfiles."""

    def parse(self, mainfile, archive, logger=None, child_archives=None):
        """Parse the YAML mainfile into an ExperimentWorkflow entry."""
        log = logger or globals()['logger']

        if archive.data is not None:
            log.debug('Archive already has data; skipping experiment YAML parse.')
            return

        text = Path(mainfile).read_text(encoding='utf-8')
        archive.data = parse_experiment_plan_document(text)

        log.info(
            'Parsed experiment %s from campaign %s.',
            archive.data.experiment_id,
            archive.data.campaign_id,
        )
