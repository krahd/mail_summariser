"""Synthetic-only, read-only mail request contract; no Outlook or account access.

A standalone protocol experiment, not a trusted bridge operation. Never import
live mail services here. All response message text comes from fixed fixtures.
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass

MAX_REQUEST_BYTES = 4096
MAX_QUERY = 160
MAX_RESULTS = 10


@dataclass(frozen=True)
class Message:
    id: str
    thread_id: str
    subject: str
    sender: str
    body: str
    unread: bool


# Distinct fixtures exercise thread ordering, not the browser demo's state.
_MESSAGES = (
    Message('fixture-001', 'thread-001', 'Workshop planning', 'alex@example.com',
            'Please review the fictional workshop schedule.', False),
    Message('fixture-002', 'thread-001', 'Re: Workshop planning', 'sam@example.com',
            'The fictional schedule is ready for review.', True),
    Message('fixture-003', 'thread-002', 'Design review', 'lee@example.com',
            'Please compare the two fictional layouts.', True),
)


class InvalidRequest(ValueError):
    pass


def _metadata(message: Message) -> dict:
    return {'id': message.id, 'thread_id': message.thread_id,
            'subject': message.subject, 'sender': message.sender,
            'unread': message.unread}


def _response(**values: object) -> dict:
    return {'protocol': 1, 'source': 'synthetic', 'ok': True, **values}


def _error() -> dict:
    return {'protocol': 1, 'source': 'synthetic', 'ok': False,
            'error': 'invalid or unsupported request'}


def dispatch(request: object) -> dict:
    """Accept only the enumerated schema; never echo request-supplied text."""
    if not isinstance(request, dict) or type(request.get('protocol')) is not int or request['protocol'] != 1:
        raise InvalidRequest
    operation = request.get('operation')
    if not isinstance(operation, str):
        raise InvalidRequest
    fields = {'protocol', 'operation'}
    if operation == 'health' and set(request) == fields:
        return _response(operations=['health', 'search', 'list_unread', 'get_thread'],
                         live_access=False, write_access=False)
    if operation in ('search', 'list_unread'):
        required = fields | ({'query'} if operation == 'search' else set())
        if not required <= set(request) <= required | {'limit'}:
            raise InvalidRequest
        limit = request.get('limit', MAX_RESULTS)
        if type(limit) is not int or not 1 <= limit <= MAX_RESULTS:
            raise InvalidRequest
        if operation == 'search':
            query = request['query']
            if not isinstance(query, str) or not 1 <= len(query) <= MAX_QUERY or not query.strip():
                raise InvalidRequest
            needle = query.strip().casefold()
            matches = [m for m in _MESSAGES if any(needle in field.casefold()
                       for field in (m.subject, m.sender, m.body))]
        else:
            matches = [m for m in _MESSAGES if m.unread]
        return _response(messages=[_metadata(m) for m in matches[:limit]],
                         truncated=len(matches) > limit)
    if operation == 'get_thread' and set(request) == fields | {'thread_id'}:
        thread_id = request['thread_id']
        if not isinstance(thread_id, str) or not 1 <= len(thread_id) <= 64:
            raise InvalidRequest
        matches = [m for m in _MESSAGES if m.thread_id == thread_id]
        return _response(messages=[{**_metadata(m), 'body': m.body} for m in matches],
                         found=bool(matches))
    raise InvalidRequest


def _unique_keys(pairs: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise InvalidRequest
        result[key] = value
    return result


def _reject_constant(_: str) -> None:
    raise InvalidRequest


def handle(raw: bytes) -> dict:
    if len(raw) > MAX_REQUEST_BYTES:
        return _error()
    try:
        request = json.loads(raw.decode('utf-8'), object_pairs_hook=_unique_keys,
                             parse_constant=_reject_constant)
        return dispatch(request)
    except (UnicodeError, ValueError, RecursionError):
        return _error()


def main() -> int:
    if len(sys.argv) != 1:
        result = _error()
    else:
        result = handle(sys.stdin.buffer.read(MAX_REQUEST_BYTES + 1))
    print(json.dumps(result, ensure_ascii=True, allow_nan=False))
    return 0 if result['ok'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
