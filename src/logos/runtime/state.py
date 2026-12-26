"""Immutable runtime state carrying the physical world and reactive jobs."""

from __future__ import annotations

from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Mapping

from ..simulation.model import WorldState
from .authority import ACTORS, Actor
from .scheduler import ActiveJob

MAX_ACTIVE_JOBS = 100


@dataclass(frozen=True, slots=True)
class RuntimeState:
    world: WorldState
    jobs: tuple[ActiveJob, ...] = ()
    actors: Mapping[str, Actor] = field(default_factory=lambda: dict(ACTORS))
    event_sequence: int = 0

    def __post_init__(self) -> None:
        if len(self.jobs) > MAX_ACTIVE_JOBS:
            raise ValueError(f"runtime state exceeds {MAX_ACTIVE_JOBS} active jobs")
        names = [job.job_id for job in self.jobs]
        if len(names) != len(set(names)):
            raise ValueError("active job IDs must be unique")
        if self.event_sequence < 0:
            raise ValueError("event_sequence must be nonnegative")
        object.__setattr__(
            self, "actors", MappingProxyType(dict(self.actors))
        )
