"""Minimal Anthropic Messages API client using only Python's standard library."""
import base64
import json
import os
import time
import urllib.error
import urllib.request

from .config import load_dotenv

load_dotenv()
API_URL = os.getenv('ANTHROPIC_BASE_URL', 'https://api.anthropic.com/v1/messages')
API_VERSION = os.getenv('ANTHROPIC_VERSION', '2026-10-21')
DEFAULT_MODEL = os.getenv('CLAUDE_MODEL', 'claude-sonnet-5-5')

class ClaudeError(RuntimeError):
    def __init__(self, message, status=None):
        super().__init__(message)
        self.status = status

def configured():
    return bool(os.getenv('ANTHROPIC_API_KEY'))

def image_block(data: bytes, media_type: str):
    return {'type': 'image', 'source': {'type': 'base64', 'media_type': media_type, 'data': base64.b64encode(data).decode('ascii')}}

def message(system: str, user_content, *, model=None, max_tokens=1200, schema=None, timeout=60):
    """Call Messages API; return text, usage and model. Raises a sanitized error."""
    key = os.getenv('ANTHROPIC_API_KEY')
    if not key:
        raise ClaudeError('ANTHROPIC_API_KEY is not configured. Copy .env.example to .env and add your key.')
    body = {'model': model or DEFAULT_MODEL, 'max_tokens': max_tokens,
            'system': system, 'messages': [{'role': 'user', 'content': user_content}]}
    if schema:
        body['output_config'] = {'format': {'type': 'json_schema', 'schema': schema}}
    request = urllib.request.Request(API_URL, data=json.dumps(body).encode('utf-8'), method='POST', headers={
        'content-type': 'application/json', 'x-api-key': key, 'anthropic-version': API_VERSION,
    })
    last_error = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                payload = json.loads(response.read().decode('utf-8'))
            text = ''.join(block.get('text', '') for block in payload.get('content', []) if block.get('type') == 'text')
            if not text:
                raise ClaudeError('Claude returned no text content.')
            return {'text': text, 'model': payload.get('model', body['model']), 'usage': payload.get('usage', {}), 'stop_reason': payload.get('stop_reason')}
        except urllib.error.HTTPError as error:
            detail = 'Claude API request failed.'
            try:
                data = json.loads(error.read().decode('utf-8'))
                detail = data.get('error', {}).get('message', detail)
            except Exception:
                pass
            if error.code == 429 or 500 <= error.code < 600:
                last_error = ClaudeError(detail, error.code)
                if attempt < 2:
                    time.sleep(0.6 * (2 ** attempt))
                    continue
            raise ClaudeError(detail, error.code) from None
        except (TimeoutError, urllib.error.URLError) as error:
            last_error = ClaudeError(f'Claude API connection failed: {getattr(error, "reason", error)}')
            if attempt < 2:
                time.sleep(0.6 * (2 ** attempt))
                continue
    raise last_error or ClaudeError('Claude API request failed.')

def json_message(system: str, user_content, schema: dict, *, model=None, max_tokens=1600, timeout=90):
    result = message(system, user_content, model=model, max_tokens=max_tokens, schema=schema, timeout=timeout)
    try:
        parsed = json.loads(result['text'])
    except json.JSONDecodeError as error:
        raise ClaudeError(f'Claude returned invalid JSON: {error}') from None
    return {**result, 'data': parsed}
