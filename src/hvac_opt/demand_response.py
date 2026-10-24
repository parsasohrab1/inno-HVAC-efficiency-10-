"""Demand-response commands from the grid authority with an audit log; the user's manual command always wins (FR-25..FR-28)."""
from dataclasses import dataclass, field


@dataclass
class DRController:
    log: list = field(default_factory=list)
    user_override: bool = False
    authorised: bool = False

    def authorise(self, who):
        self.authorised = True; self.log.append(("authorised", who))

    def user_set_override(self, on, who="user"):
        self.user_override = on; self.log.append(("override_on" if on else "override_off", who))

    def command(self, kind, value, who="grid"):
        """Return the effective setpoint offset for `kind` in {'raise_setpoint', 'reduce_power'}; ignored without authorisation or when the user overrides."""
        if not self.authorised:
            self.log.append(("rejected_no_authorisation", who, kind)); return 0.0
        if self.user_override:
            self.log.append(("ignored_user_override", who, kind)); return 0.0
        self.log.append(("applied", who, kind, value)); return float(value)
