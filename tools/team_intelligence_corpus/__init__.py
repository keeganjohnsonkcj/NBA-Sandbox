"""Authoring package for the Team Intelligence Pack corpus."""

from .priority_b import PRIORITY_B_BUILDERS
from .round1_teams import ROUND1_BUILDERS
from .scaffold_teams import SCAFFOLD_BUILDERS

ALL_BUILDERS = {}
ALL_BUILDERS.update(ROUND1_BUILDERS)
ALL_BUILDERS.update(SCAFFOLD_BUILDERS)
ALL_BUILDERS.update(PRIORITY_B_BUILDERS)
