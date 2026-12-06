"""Exact same-clock frame deadlines, including newline within a read quantum."""
import os
from contextlib import contextmanager

import pytest

from anima.service import FDControl, ServiceFailure


class Clock:
    def __init__(self): self.value = 0.0
    def now(self): return self.value


@contextmanager
def pipe_control():
    read, write = os.pipe()
    clock = Clock()
    with os.fdopen(read, 'rb', buffering=0) as stream:
        control = FDControl(stream, clock=clock.now)
        try:
            yield control, write, clock
        finally:
            control.close()
            os.close(write)


@pytest.mark.parametrize('arrival,accepted', [(4.999, True), (5.0, False), (5.001, False)])
@pytest.mark.parametrize('same_quantum', [False, True])
def test_newline_deadline_before_at_after_within_or_between_reads(monkeypatch, arrival, accepted, same_quantum):
    with pipe_control() as (control, write, clock):
        original = os.read
        def read(fd, size):
            value = original(fd, size)
            if value == b'\n': clock.value = arrival
            return value
        monkeypatch.setattr(os, 'read', read)
        if same_quantum:
            os.write(write, b'{"op":"status"}\n')
        else:
            os.write(write, b'{"op":"status"}')
            assert control.read(0) is None
            clock.value = 4.99
            os.write(write, b'\n')
        if accepted:
            assert control.read(0) == {'op': 'status'}
        else:
            with pytest.raises(ServiceFailure, match='FRAME_TIMEOUT'):
                control.read(0)
        info = control.frame_status()
        assert info['first_byte_at'] == 0.0
        assert info['deadline_at'] == 5.0
        assert info['completed_at'] == arrival
        assert info['outcome'] == ('ACCEPTED' if accepted else 'REJECTED')
        assert info['accepted_at'] == (arrival if accepted else None)
        assert info['expired_at'] == (None if accepted else 5.0)
        assert info['rejected_at'] == (None if accepted else arrival)


def test_timeout_separates_deadline_from_detection():
    with pipe_control() as (control, write, clock):
        os.write(write, b'{')
        assert control.read(0) is None
        clock.value = 5.2
        with pytest.raises(ServiceFailure, match='FRAME_TIMEOUT'):
            control.read(0)
        info = control.frame_status()
        assert info['expired_at'] == info['deadline_at'] == 5.0
        assert info['rejected_at'] == 5.2
        assert info['completed_at'] is None
        assert info['reason'] == 'FRAME_TIMEOUT'


def test_frame_metadata_is_a_copy_and_only_latest_frame_is_retained():
    with pipe_control() as (control, write, clock):
        os.write(write, b'{"op":"status"}\n{"op":"stop"}\n')
        assert control.read(0)['op'] == 'status'
        snapshot = control.frame_status()
        snapshot['deadline_at'] = -1
        assert control.frame_status()['deadline_at'] == 5.0
        clock.value = 7.0
        assert control.read(0)['op'] == 'stop'
        assert control.frame_status()['first_byte_at'] == 7.0
        assert control.frame_status()['deadline_at'] == 12.0
        assert snapshot['first_byte_at'] == 0.0


@pytest.mark.parametrize('payload,reason', [(b'\xff\n','INVALID_FRAME'),(b'{\n','INVALID_FRAME'),(b'null\n','INVALID_CONTROL')])
def test_invalid_complete_frame_preserves_timing(payload, reason):
    with pipe_control() as (control, write, clock):
        os.write(write, payload)
        with pytest.raises(ServiceFailure, match=reason):
            control.read(0)
        info = control.frame_status()
        assert info['first_byte_at'] == info['completed_at'] == info['rejected_at'] == 0.0
        assert info['outcome'] == 'REJECTED'
        assert info['reason'] == reason
        assert info['accepted_at'] is None
        assert info['expired_at'] is None


def test_blank_line_and_empty_read_do_not_leave_a_live_deadline():
    with pipe_control() as (control, write, clock):
        os.write(write, b'\n')
        assert control.read(0) is None
        assert control.started is None
        assert control.frame_status()['outcome'] == 'IGNORED'
        clock.value = 20.
        assert control.read(0) is None
