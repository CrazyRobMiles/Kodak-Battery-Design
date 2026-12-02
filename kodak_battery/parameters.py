"""Load and check millimetre parameters before building any solids."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_parameters(path=None):
    values = json.loads((ROOT/'parameters.json').read_text(encoding='utf-8'))
    expected = set(json.loads((ROOT/'parameter_notes.json').read_text(encoding='utf-8')))
    if set(values) != expected:
        raise ValueError('parameters.json must contain exactly the documented parameter names')
    if path and Path(path).resolve() != ROOT/'parameters.json':
        overrides = json.loads(Path(path).read_text(encoding='utf-8'))
        if not isinstance(overrides, dict) or set(overrides)-expected:
            raise ValueError('Unknown parameter names in overrides')
        values.update(overrides)
    validate_parameters(values)
    return values


def validate_parameters(p):
    for key, value in p.items():
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError(key+' must be a finite number in mm')
        if value < 0 or (value == 0 and key != 'FitGap'):
            raise ValueError(key+' must be positive (FitGap may be zero)')
    def require(ok, message):
        if not ok:
            raise ValueError(message)
    require(p['Height'] > p['Floor']+p['LidThickness']+p['TongueDepth'], 'Body height leaves no usable cavity')
    require(p['BevelZHeight'] < p['Height'], 'BevelZHeight must be less than Height')
    require(p['CapHeight'] >= p['Height'], 'Handle must be at least as thick as the battery segment')
    require(p['CapWidth'] >= p['Width'], 'Handle width must cover the battery segment')
    require(p['CapRadius'] < min(p['CapHeight'], p['CapLength']), 'Handle radius exceeds its envelope')
    require(p['EndEdgeBevel'] < min(p['Floor'], p['LidThickness']), 'EndEdgeBevel must be smaller than the floor and lid')
    require(p['TopViewLowerDepth']+p['TopViewUpperDepth']+2*(p['Wall']+p['FitGap']+p['TongueWall']) < p['Width'], 'Bevels and walls leave no opening')
    require(p['IndentLength']+2*p['IndentWeb'] < p['Width']-2*p['Wall'], 'Indent backing exceeds cavity width')
    require(p['IndentDepth']+p['IndentWeb'] < p['Height']-p['Floor'], 'Indent backing reaches the floor')
    require(p['DividerHeight']+p['Floor'] < p['Height']-p['LidThickness']-p['TongueDepth'], 'Divider reaches the lid tongue')
    require(p['WireDepth'] < p['DividerHeight'] and p['WireWidth'] < p['Width']-2*p['Wall'], 'Wire notch exceeds the divider')
    require(p['SlotDepth'] < p['Height'] and p['SlotLength'] < p['NoseLength'], 'Contact slots exceed the nose')
    pitch = (p['FifthSmallSlotEdge']-p['FirstSmallSlotEdge'])/4
    require(pitch > p['SlotWidth'], 'Small contact slots overlap or are out of order')
    require(p['KeyEdgeOffset']+p['KeyWidth'] < p['FirstSmallSlotEdge'], 'Large slot overlaps the first small slot')
    require(p['FifthSmallSlotEdge']+p['SlotWidth'] < p['Width']-p['TopViewUpperDepth'], 'Last small slot reaches the far bevel')
    require(p['KeyEdgeOffset'] > p['TopViewLowerDepth'], 'Large slot reaches the near bevel')
    require(p['HandlePilot'] < p['HandleClearance'] < p['HandleHead'] < 2*p['BossRadius'], 'Handle hole/head sizes exceed the receiver stock')
    require((p['HandleHead']-p['HandleClearance'])/2 < p['TabThickness'], 'Handle countersink is deeper than the tab')
    require(p['TabHolePitch']+p['HandleHead'] < p['TabWidth'] <= p['Width'], 'Tab holes or tab width exceed their stock')
    require(p['HandleHead'] < p['TabLength'], 'Handle countersink exceeds tab length')
    require(p['PilotDiameter'] < p['ClearanceDiameter'] < p['HeadDiameter'] < 2*p['BossRadius'], 'Lid hole/head sizes exceed boss stock')
    require(p['HeadDepth'] < p['LidThickness'], 'Lid counterbore is deeper than the lid')
    require(p['ReceiverHeight'] > .8 and p['ReceiverHeight'] < p['Height']-p['LidThickness']-p['Floor'], 'Receiver boss reaches the floor or has no pilot engagement')
    front = p['IndentX']+p['IndentDepth']+p['IndentWeb']+2*p['BossRadius']+2*p['FitGap']
    rear = p['Length']-p['CapLength']-p['TabLength']-p['BossInset']-p['BossRadius']-p['FitGap']
    require(rear > front, 'Body is too short for the lid tongues and screw bosses')
    require(p['ElectronicsLength']+p['DividerThickness']+p['NoseLength']+p['FlangeLength']+2*p['Wall'] < p['Length']-p['CapLength'], 'Bay allocation exceeds the battery segment')
    require(p['LockSeatDepth'] < p['CapLength'] and p['LockAxleDiameter'] < p['LockSeatDiameter'] < p['CapHeight'], 'Lock provision exceeds the handle')
