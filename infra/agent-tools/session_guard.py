"""Session limits for KESTREL's AI agents. ID-3.3.8, under the sessions section of
infra/identity/agents.yaml and AMP Section 7.

Both acting agents hold their sessions to the same rule. The planning tool gateway and
the coding agent's analyzer each keep one SessionGuard, so the rule is enforced where every
action passes, outside the model:
  (1) a session ends once it has run for its maximum, however often its credential is
      re-minted, and resumes only when its own person authorizes it again,
  (2) a session is suspended when its denials reach the registered count, below the kill
      switch's own signal, or at once when it asks for an action its registration does
      not hold, and the ISSO is alerted through the suspension record, and
  (3) a suspended session resumes only when a person in a role the register names for
      that state authorizes it, and the resumption is logged with the person and the time.
Each service images this module with its own code, so neither depends on the other.
"""
import time


class SessionHeld(Exception):
    """The session may not act, with the reason."""


class SessionGuard:
    def __init__(self, limits, registered_actions, clock=time.time):
        self.max_seconds = int(limits['max_minutes']) * 60
        self.denial_limit = int(limits['suspend_after_denials'])
        self.on_unregistered = bool(limits.get('suspend_on_unregistered_action', True))
        self.resume_roles = {k: set(v) for k, v in limits['resume'].items()}
        self.actions = set(registered_actions)
        self.clock = clock
        self.sessions = {}

    def _get(self, sid):
        return self.sessions.setdefault(sid, {'started': self.clock(), 'denials': 0, 'status': 'active', 'reason': None})

    def check(self, sid, action):
        """Return None while the session may act. Otherwise return (state, reason) the first
        time it changes state, and raise SessionHeld on every later call."""
        s = self._get(sid)
        if s['status'] != 'active':
            raise SessionHeld(f"the session is {s['status']}: {s['reason']}")
        if self.clock() - s['started'] > self.max_seconds:
            return self._set(s, 'timed-out', f'the session passed its {self.max_seconds // 60}-minute limit')
        if self.on_unregistered and action not in self.actions:
            return self._set(s, 'suspended', f'it asked for {action}, which its registration does not hold')
        return None

    def denied(self, sid):
        """Count a denial, and return (state, reason) when the count suspends the session."""
        s = self._get(sid)
        s['denials'] += 1
        if s['status'] == 'active' and s['denials'] >= self.denial_limit:
            return self._set(s, 'suspended', f"{s['denials']} actions denied in one session")
        return None

    def resume(self, sid, by, role):
        """Authorize a held session to go on. A timed-out session gets a fresh window."""
        s = self._get(sid)
        if s['status'] == 'active':
            raise ValueError('the session is not held')
        if role not in self.resume_roles.get(s['status'], set()):
            raise PermissionError(f"a {s['status']} session resumes only on a {' or '.join(sorted(self.resume_roles.get(s['status'], set())))}")
        if not by:
            raise PermissionError('a resumption names the person who authorized it')
        held = s['status']
        s.update(status='active', reason=None, denials=0, started=self.clock() if held == 'timed-out' else s['started'])
        return {'by': by, 'role': role, 'resumed_from': held, 'at': int(self.clock())}

    @staticmethod
    def _set(s, state, reason):
        s.update(status=state, reason=reason)
        return state, reason
